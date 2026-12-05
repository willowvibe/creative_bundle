"""Render a raw-footage edit: GPU segments, piece assembly, audio mix, captions, mux.

Stages (each cached under ``out/``; caches are keyed by a hash of what went into them, so editing one
shot re-renders only that shot and the pieces around it):

  gfx       draw the label / step / title / list / end-card / watermark PNGs the project does not provide
  segments  one clip per shot on the GPU: NVDEC decode, libplacebo per-frame crop zoom + 4K->1080p scale
            + grade, NVENC; overlays burned in from their absolute timeline windows. Photos are scaled and
            graded once to a still, then zoomed per frame by libplacebo; the end card is composed once
            and looped (both used to be CPU zoompan / boxblur at 4K on every frame)
  video     body pieces (shot minus its transition overlaps) and transition pieces (xfade of tail and
            head), all encoded alike with the channel watermark, then stream-copy concat
  audio     kitchen sound per shot (1x under sped-up shots), voice chunks, ducked music, SFX, -14 LUFS
  captions  whole narration sentences mapped to voice chunks -> .srt
  mux       video + mix -> final mp4 (video stream-copied)

Extra stages (never part of a full run): ``voice`` generates missing scene voice files (paid, ElevenLabs),
``pauses`` lists the pauses in each voice file to help choose chunk boundaries.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

from video_editor_core.constants import REPO_ROOT
from video_editor_ffmpeg.run import run_ffmpeg

from video_editor_pipelines.footage_edit import timeline as tl
from video_editor_pipelines.footage_edit.captions import write_srt
from video_editor_pipelines.footage_edit.edl import Edit, Shot
from video_editor_pipelines.footage_edit.graphics import ensure_graphics, gfx_path, watermark_path

STAGES = ("plan", "gfx", "segments", "video", "audio", "captions", "mux")
EXTRA_STAGES = ("voice", "pauses")
_TIMEOUT = 3600.0
#: bump to invalidate cached segments/pieces when the render recipe changes
_RECIPE = "footage-edit/4"

Log = Callable[[str], None]


@dataclass
class Ctx:
    edit: Edit
    preview: bool = False
    log: Log = print

    @property
    def size(self) -> tuple[int, int]:
        e = self.edit
        return (e.width // 2, e.height // 2) if self.preview else (e.width, e.height)

    @property
    def suffix(self) -> str:
        return "_preview" if self.preview else ""

    def dir(self, name: str) -> Path:
        d = self.edit.out / name
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def video_out(self) -> Path:
        return self.edit.out / f"video{self.suffix}.mp4"

    @property
    def final_out(self) -> Path:
        return self.edit.out / f"{self.edit.slug}{self.suffix}.mp4"


def _run(cmd: list[str]) -> None:
    run_ffmpeg(cmd, timeout=_TIMEOUT)


def enc_args(edit: Edit) -> list[str]:
    """One encoder setting for segments and pieces, so pieces stream-copy concat cleanly."""
    e = edit.encoder
    return [
        "-c:v",
        "h264_nvenc",
        "-preset",
        e.preset,
        "-cq",
        str(e.cq),
        "-b:v",
        "0",
        "-g",
        str(edit.fps),
        "-bf",
        "0",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(edit.fps),
        "-video_track_timescale",
        "15360",
        "-an",
    ]


@cache
def _file_sig(path: str) -> str:
    p = Path(path)
    st = p.stat()
    if st.st_size < 8_000_000:  # small files (PNGs): content hash, so a redraw is noticed
        return hashlib.sha1(p.read_bytes()).hexdigest()[:16]
    return f"{st.st_size}:{int(st.st_mtime)}"


def _digest(*parts: Any) -> str:
    return hashlib.sha1(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:10]


def _cached(d: Path, stem: str, key: str, ext: str) -> tuple[Path, bool]:
    """``d/stem-key.ext`` and whether it exists; removes stale ``stem-*.ext`` siblings."""
    out = d / f"{stem}-{key}{ext}"
    for old in d.glob(f"{stem}-*{ext}"):
        if old != out:
            old.unlink()
    return out, out.exists()


# ---------------------------------------------------------------- zoom + overlays
def placebo_crop(shot: Shot, dur: float, fps: int) -> str:
    """libplacebo crop options (evaluated per frame, ``t`` in seconds) for the shot's zoom."""
    d = max(dur - 1 / fps, 1 / fps)
    p = f"min(t/{d:.3f},1)"
    if shot.zoom == "push":
        z = f"(1+0.07*{p})"
    elif shot.zoom == "pull":
        z = f"(1.10-0.10*{p})"
    elif shot.zoom == "punch":  # eased 13-frame punch-in to 1.45x, then a slow drift
        q = f"min(t/{13 / fps:.3f},1)"
        z = f"(1+0.45*({q}*{q}*(3-2*{q}))+0.04*{p})"
    else:
        return ""
    fx, fy = shot.focus
    return (
        f"crop_w='iw/{z}':crop_h='ih/{z}':crop_x='max(0,min(iw-cw,iw*{fx}-cw/2))':"
        f"crop_y='max(0,min(ih-ch,ih*{fy}-ch/2))':"
    )


def overlay_graph(
    edit: Edit, base: str, first_input: int, dur: float, ovs: list[tuple[str, float, float]], w: int
) -> tuple[list[str], list[str], str]:
    """Inputs + filter steps that burn ``ovs`` (png, a, b in local seconds) onto stream ``base``:
    0.25 s alpha fades and a small rise on entry."""
    fps = edit.fps
    inputs: list[str] = []
    fc: list[str] = []
    prev = base
    for j, (png, a, b) in enumerate(ovs):
        inputs += [
            "-loop",
            "1",
            "-framerate",
            str(fps),
            "-t",
            f"{dur:.3f}",
            "-i",
            str(gfx_path(edit, png)),
        ]
        k = first_input + j
        f = [f"scale={w}:-1", "format=rgba"]
        if a > 0:
            f.append(f"fade=in:st={a:.3f}:d=0.25:alpha=1")
        if b - 0.25 < dur:
            f.append(f"fade=out:st={max(b - 0.25, 0):.3f}:d=0.25:alpha=1")
        fc.append(f"[{k}:v]{','.join(f)}[o{j}]")
        rise = int(30 * w / edit.width)
        fc.append(
            f"[{prev}][o{j}]overlay=x=0:y='{rise}*max(0,1-(t-({a:.3f}))/0.3)':"
            f"enable='between(t,{max(a, 0):.3f},{b:.3f})':eof_action=pass[ov{j}]"
        )
        prev = f"ov{j}"
    return inputs, fc, prev


# ---------------------------------------------------------------- segments
def _still(ctx: Ctx, src: Path, extra: str = "", stem: str = "still") -> Path:
    """Scale/crop a photo to 2x the output and grade it once -> a lossless yuv420p frame (.y4m).

    YUV, not an RGB PNG: libplacebo would treat an RGB still as sRGB and shift its tone curve."""
    e = ctx.edit
    w, h = ctx.size
    key = _digest(_RECIPE, str(src), _file_sig(str(src)), w, h, e.grade.eq, extra)
    out, ok = _cached(ctx.dir("stills"), f"{stem}-{src.stem}", key, ".y4m")
    if not ok:
        vf = (
            f"scale={2 * w}:{2 * h}:force_original_aspect_ratio=increase,crop={2 * w}:{2 * h},"
            f"{extra}{e.grade.eq},format=yuv420p"
        )
        _run(
            ["ffmpeg", "-y", "-i", str(src), "-vf", vf, "-frames:v", "1", "-strict", "-1", str(out)]
        )
    return out


def _endcard_frame(ctx: Ctx) -> Path:
    """The end card composed once at the output size as a lossless yuv420p frame."""
    e = ctx.edit
    ec = e.endcard
    assert ec is not None
    w, h = ctx.size
    bg = e.photo_path(ec.photo)
    txt = gfx_path(e, ec.text_png)
    blur = max(round(ec.blur * w / e.width), 1)
    key = _digest(
        _RECIPE, str(bg), _file_sig(str(bg)), _file_sig(str(txt)), w, h, ec.model_dump(), e.grade.eq
    )
    out, ok = _cached(ctx.dir("stills"), "endcard", key, ".y4m")
    if not ok:
        vf = (
            f"scale={2 * w}:{2 * h}:force_original_aspect_ratio=increase,crop={2 * w}:{2 * h},"
            f"boxblur={blur}:3,eq=brightness={ec.brightness}:saturation={ec.saturation},"
            f"{e.grade.eq},scale={w}:{h},format=yuv420p"
        )
        _run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(bg),
                "-i",
                str(txt),
                "-filter_complex",
                f"[0]{vf}[b];[1]scale={w}:{h}[t];[b][t]overlay,format=yuv420p",
                "-frames:v",
                "1",
                "-pix_fmt",
                "yuv420p",
                "-strict",
                "-1",
                str(out),
            ]
        )
    return out


def segment_key(ctx: Ctx, i: int) -> str:
    e = ctx.edit
    s = e.shots[i]
    if s.is_clip:
        assert s.clip is not None
        files = [e.clip_path(s.clip)]
    elif s.photo:
        files = [e.photo_path(s.photo)]
    else:
        assert e.endcard is not None
        files = [e.photo_path(e.endcard.photo), gfx_path(e, e.endcard.text_png)]
    src = [(str(f), _file_sig(str(f))) for f in files]
    ovs = tl.shot_overlays(e, i)
    pngs = [_file_sig(str(gfx_path(e, p))) for p, _, _ in ovs]
    return _digest(
        _RECIPE,
        s.model_dump(),
        s.frames(e.fps),
        src,
        e.endcard.model_dump() if s.endcard and e.endcard else None,
        ovs,
        pngs,
        ctx.size,
        e.fps,
        e.grade.model_dump(),
        enc_args(e),
        s.clip in e.portrait,
    )


def render_segment(ctx: Ctx, i: int) -> Path:
    e = ctx.edit
    s = e.shots[i]
    out, ok = _cached(ctx.dir("seg"), f"{i:02d}", segment_key(ctx, i), ".mp4")
    if ok:
        return out
    n = s.frames(e.fps)
    dur = n / e.fps
    w, h = ctx.size
    g = e.grade
    if s.endcard:
        frame = _endcard_frame(ctx)
        _run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(frame),
                "-vf",
                f"loop=loop={n - 1}:size=1:start=0,setpts=N/{e.fps}/TB,format=yuv420p",
                *enc_args(e),
                "-frames:v",
                str(n),
                str(out),
            ]
        )
        return out
    if s.photo:
        still = _still(ctx, e.photo_path(s.photo))
        head = ["ffmpeg", "-y", "-init_hw_device", "vulkan", "-i", str(still)]
        # one decoded frame, repeated n times; libplacebo zooms it per frame (t from the pts)
        vf = (
            f"loop=loop={n - 1}:size=1:start=0,setpts=N/{e.fps}/TB,"
            f"libplacebo=w={w}:h={h}:{placebo_crop(s, dur, e.fps)}range=tv:format=yuv420p"
        )
    else:
        assert s.clip is not None and s.out is not None
        pre = f"crop=iw:iw*9/16:0:(ih-iw*9/16)*{s.ycrop}," if s.clip in e.portrait else ""
        # GPU: NVDEC decode; libplacebo does the per-frame zoom crop, the 4K->1080p scale and most of
        # the grade; the warm colorbalance runs on the small frame. tpad holds the last frame if the
        # source runs out, so every segment has exactly n frames.
        head = [
            "ffmpeg",
            "-y",
            "-init_hw_device",
            "vulkan",
            "-hwaccel",
            "cuda",
            "-ss",
            f"{s.in_}",
            "-t",
            f"{s.out - s.in_ + 0.2}",
            "-i",
            str(e.clip_path(s.clip)),
        ]
        vf = (
            f"{pre}setpts=(PTS-STARTPTS)/{s.speed},fps={e.fps},"
            f"libplacebo=w={w}:h={h}:{placebo_crop(s, dur, e.fps)}contrast={g.contrast}:"
            f"saturation={g.saturation}:gamma={g.gamma}:format=yuv420p,"
            f"colorbalance={g.colorbalance},tpad=stop_mode=clone:stop={e.fps}"
        )
    ins, fc, last = overlay_graph(e, "b0", 1, dur, tl.shot_overlays(e, i), w)
    graph = ";".join([f"[0:v]{vf}[b0]", *fc, f"[{last}]format=yuv420p[vout]"])
    _run(
        [
            *head,
            *ins,
            "-filter_complex",
            graph,
            "-map",
            "[vout]",
            *enc_args(e),
            "-frames:v",
            str(n),
            str(out),
        ]
    )
    return out


def stage_segments(ctx: Ctx) -> list[Path]:
    e = ctx.edit
    with ThreadPoolExecutor(
        e.encoder.workers
    ) as ex:  # 4 NVDEC/NVENC sessions fit a 4 GB laptop GPU
        outs = list(ex.map(lambda i: render_segment(ctx, i), range(len(e.shots))))
    ctx.log(f"segments: {len(outs)} ready")
    return outs


# ---------------------------------------------------------------- assembly
def _watermark_filter(ctx: Ctx, t0: float, t1: float, wm_input: int) -> tuple[str, str] | None:
    """(filter for the watermark input, overlay enable expr) for a piece spanning [t0, t1), or None."""
    e = ctx.edit
    wm = e.watermark
    if wm is None:
        return None
    ec = tl.endcard_start(e)
    end = ec + wm.after_endcard if ec is not None else None
    if end is not None and t0 >= end:
        return None
    w, _ = ctx.size
    f = [f"scale={w}:-1", "format=rgba"]
    enable = "1"
    if end is not None and t1 > end - 0.3:
        f.append(f"fade=out:st={max(end - 0.3 - t0, 0):.3f}:d=0.3:alpha=1")
        enable = f"lte(t,{end - t0:.3f})"
    return f"[{wm_input}:v]{','.join(f)}[wm]", enable


def piece_cmd(ctx: Ctx, p: tl.Piece, segs: list[Path], out: Path) -> list[str]:
    e = ctx.edit
    fps = e.fps
    t0 = p.start / fps
    wmf = _watermark_filter(ctx, t0, t0 + p.frames / fps, 2 if p.kind == "trans" else 1)
    wm_path = watermark_path(e)
    if p.kind == "trans":
        ins = ["-i", str(segs[p.shot - 1]), "-i", str(segs[p.shot])]
        fc = [
            f"[0:v]trim=start_frame={p.a},setpts=PTS-STARTPTS,settb=AVTB,fps={fps}[a]",
            f"[1:v]trim=end_frame={p.frames},setpts=PTS-STARTPTS,settb=AVTB,fps={fps}[b]",
            f"[a][b]xfade=transition={p.xfade}:duration={p.frames / fps:.4f}:offset=0,"
            f"format=yuv420p[v0]",
        ]
    else:
        ins = ["-hwaccel", "cuda", "-i", str(segs[p.shot])]
        fc = [f"[0:v]trim=start_frame={p.a}:end_frame={p.b},setpts=PTS-STARTPTS,format=yuv420p[v0]"]
    if wmf is not None and wm_path is not None:
        ins += ["-loop", "1", "-framerate", str(fps), "-i", str(wm_path)]
        fc += [wmf[0], f"[v0][wm]overlay=0:0:shortest=1:enable='{wmf[1]}',format=yuv420p[v]"]
    else:
        fc.append("[v0]null[v]")
    return [
        "ffmpeg",
        "-y",
        *ins,
        "-filter_complex",
        ";".join(fc),
        "-map",
        "[v]",
        *enc_args(e),
        "-frames:v",
        str(p.frames),
        str(out),
    ]


def count_frames(path: Path) -> int:
    r = run_ffmpeg(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_packets",
            "-select_streams",
            "v",
            "-show_entries",
            "stream=nb_read_packets",
            "-of",
            "csv=p=0",
            str(path),
        ]
    )
    return int(r.stdout.strip() or 0)


def stage_video(ctx: Ctx) -> Path:
    e = ctx.edit
    segs = [render_segment(ctx, i) for i in range(len(e.shots))]  # cached: returns paths
    seg_keys = [p.stem.split("-", 1)[1] for p in segs]
    wm = watermark_path(e)
    wm_sig = [
        e.watermark.model_dump() if e.watermark else None,
        _file_sig(str(wm)) if wm and wm.exists() else None,
        tl.endcard_start(e),
    ]
    d = ctx.dir(f"pieces{ctx.suffix}")
    jobs, order = [], []
    for p in tl.plan_pieces(e):
        used = seg_keys[p.shot - 1 : p.shot + 1] if p.kind == "trans" else [seg_keys[p.shot]]
        key = _digest(_RECIPE, p.__dict__, used, wm_sig, enc_args(e), ctx.size)
        out, ok = _cached(d, f"{p.kind[0]}{p.shot:02d}", key, ".mp4")
        if not ok:
            jobs.append(piece_cmd(ctx, p, segs, out))
        order.append(out)
    with ThreadPoolExecutor(e.encoder.piece_workers) as ex:
        list(ex.map(_run, jobs))
    lst = d / "list.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in order))
    _run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(lst),
            "-c",
            "copy",
            str(ctx.video_out),
        ]
    )
    got, want = count_frames(ctx.video_out), tl.total_frames(e)
    flag = "" if got == want else f"  WARN expected {want} frames"
    ctx.log(
        f"video: {ctx.video_out.name} {got} frames ({got / e.fps:.2f}s) from {len(order)} "
        f"pieces ({len(jobs)} rendered){flag}"
    )
    return ctx.video_out


# ---------------------------------------------------------------- audio
@cache
def _has_audio(path: str) -> bool:
    r = run_ffmpeg(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=index",
            "-of",
            "csv=p=0",
            path,
        ]
    )
    return bool(r.stdout.strip())


def kitchen_cmd(edit: Edit, s: Shot, dur: float, out: Path) -> list[str] | None:
    """Kitchen (on-camera) sound for one shot: an override clip, atempo up to ``atempo_max``,
    or the clip's own 1x sound from the in point under a sped-up picture."""
    if s.kitchen is not None:
        src = edit.clip_path(s.kitchen.clip)
        return [
            "ffmpeg",
            "-y",
            "-ss",
            f"{s.kitchen.at}",
            "-t",
            f"{dur}",
            "-i",
            str(src),
            "-af",
            "aresample=48000",
            "-ac",
            "2",
            str(out),
        ]
    assert s.clip is not None and s.out is not None
    src = edit.clip_path(s.clip)
    if not _has_audio(str(src)):
        return None
    if s.speed <= edit.audio.atempo_max:  # atempo keeps pitch
        af = f"atempo={s.speed}" if s.speed != 1 else "anull"
        return [
            "ffmpeg",
            "-y",
            "-ss",
            f"{s.in_}",
            "-t",
            f"{s.out - s.in_}",
            "-i",
            str(src),
            "-af",
            f"{af},aresample=48000",
            "-ac",
            "2",
            str(out),
        ]
    return [
        "ffmpeg",
        "-y",
        "-ss",
        f"{s.in_}",
        "-t",
        f"{dur}",
        "-i",
        str(src),
        "-af",
        "aresample=48000",
        "-ac",
        "2",
        str(out),
    ]


def stage_audio(ctx: Ctx) -> Path:
    e = ctx.edit
    a = e.audio
    aud = ctx.dir("aud")
    st, total = tl.starts(e), tl.total(e)
    parts: list[tuple[Path, float, float]] = []
    jobs = []
    for i, s in enumerate(e.shots):
        if not s.is_clip:
            continue
        dur = tl.shot_dur(e, i)
        key = _digest(_RECIPE, s.model_dump(), dur, a.atempo_max)
        f, ok = _cached(aud, f"k{i:02d}", key, ".wav")
        if not ok:
            cmd = kitchen_cmd(e, s, dur, f)
            if cmd is None:
                continue
            jobs.append(cmd)
        parts.append((f, st[i], dur))
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(_run, jobs))
    inputs: list[str] = []
    fc: list[str] = []
    mix: list[str] = []
    for j, (f, t, d) in enumerate(parts):
        inputs += ["-i", str(f)]
        ms = int(t * 1000)
        fc.append(
            f"[{j}:a]atrim=0:{d:.3f},afade=t=in:d=0.12,afade=t=out:st={max(d - 0.2, 0):.3f}:"
            f"d=0.2,adelay={ms}|{ms}[k{j}]"
        )
        mix.append(f"[k{j}]")
    n = len(parts)
    beds: list[str] = []
    if n:
        fc.append(
            f"{''.join(mix)}amix=inputs={n}:normalize=0:dropout_transition=0,highpass=f=90,"
            f"afftdn=nr=10:nf=-50,dynaudnorm=f=400:g=25:m=6,volume={a.kitchen_db}dB[kit]"
        )
    # voice
    events, warns = tl.voice_events(e)
    for w in warns:
        ctx.log(f"WARN {w}")
    vlab = []
    for j, ev in enumerate(events):
        inputs += ["-i", str(e.voice_path(ev.scene))]
        k = n + j
        ms = int(ev.t * 1000)
        fc.append(
            f"[{k}:a]aresample=48000,atrim={ev.start}:{ev.end + 0.08},asetpts=PTS-STARTPTS,"
            f"afade=t=out:st={ev.end - ev.start:.3f}:d=0.08,adelay={ms}|{ms},volume=1.0[v{j}]"
        )
        vlab.append(f"[v{j}]")
    nv = len(vlab)
    m = n + nv
    if nv:
        fc.append(
            f"{''.join(vlab)}amix=inputs={nv}:normalize=0,highpass=f=70,"
            f"acompressor=threshold=-20dB:ratio=2.5:attack=5:release=120,"
            f"apad=whole_dur={total:.2f}[voice]"
        )
        fc.append("[voice]asplit=3[vo][sc1][sc2]")
        beds.append("[vo]")
    if n:
        if nv:
            fc.append(
                "[kit][sc2]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=300[kitd]"
            )
            beds.append("[kitd]")
        else:
            beds.append("[kit]")
    # music bed: loop, quiet, ducked under voice, lifted on the end card (no voice there)
    music = e.music_path()
    if music.exists():
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        ec = tl.endcard_start(e)
        lift = (
            f"volume='if(gte(t,{ec:.2f}),{a.endcard_music_gain},1)':eval=frame,"
            if ec is not None
            else ""
        )
        fc.append(
            f"[{m}:a]aresample=48000,atrim=0:{total:.2f},volume={a.music_db}dB,{lift}"
            f"afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3[mus]"
        )
        if nv:
            fc.append(
                "[mus][sc1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[musd]"
            )
            beds.append("[musd]")
        else:
            beds.append("[mus]")
        m += 1
    else:
        ctx.log(f"WARN no music bed: {music} not found")
    # SFX
    sl = []
    for j, (name, t, vol) in enumerate(tl.sfx_events(e)):
        inputs += ["-i", str(e.sfx_path(name))]
        ms = max(int(t * 1000), 0)
        fc.append(f"[{m + j}:a]aresample=48000,volume={vol}dB,adelay={ms}|{ms}[s{j}]")
        sl.append(f"[s{j}]")
    if sl:
        fc.append(f"{''.join(sl)}amix=inputs={len(sl)}:normalize=0[sfx]")
        beds.append("[sfx]")
    if not beds:
        raise ValueError("nothing to mix: no kitchen sound, voice, music or SFX")
    fc.append(f"{''.join(beds)}amix=inputs={len(beds)}:normalize=0,atrim=0:{total:.2f}[mix]")
    pre = e.out / "mix_pre.wav"
    _run(
        [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex",
            ";".join(fc),
            "-map",
            "[mix]",
            "-ac",
            "2",
            "-ar",
            "48000",
            str(pre),
        ]
    )
    # gain to the target loudness + limiter (predictable, per phone-vlog-edit notes)
    r = run_ffmpeg(
        ["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "ebur128=peak=true", "-f", "null", "-"]
    )
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    out = e.out / "mix.wav"
    _run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(pre),
            "-af",
            f"volume={a.lufs - lufs + 0.3:.2f}dB,alimiter=limit=0.89:level=false",
            str(out),
        ]
    )
    ctx.log(f"audio: pre {lufs:.1f} LUFS -> {out.name} (target {a.lufs:.0f})")
    return out


# ---------------------------------------------------------------- captions, mux
def stage_captions(ctx: Ctx) -> Path:
    e = ctx.edit
    out = e.out / f"{e.slug}.{e.language}.srt"
    events, _ = tl.voice_events(e)
    n = write_srt(e.path(e.narration), events, out)
    ctx.log(f"captions: {n} cues -> {out.name}")
    return out


def stage_mux(ctx: Ctx) -> Path:
    e = ctx.edit
    _run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(ctx.video_out),
            "-i",
            str(e.out / "mix.wav"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(ctx.final_out),
        ]
    )
    ctx.log(f"mux: {ctx.final_out}")
    return ctx.final_out


# ---------------------------------------------------------------- plan, voice, pauses
def stage_plan(ctx: Ctx) -> dict[str, Any]:
    e = ctx.edit
    st = tl.starts(e)
    for i, (s, t) in enumerate(zip(e.shots, st, strict=True)):
        src = s.clip if s.is_clip else (s.photo or "endcard")
        ctx.log(
            f"{i:02d} {t:7.2f}  {tl.shot_dur(e, i):5.2f}s  src={src} {s.trans:5s} "
            f"{s.zoom:5s} {s.label}"
        )
    _, warns = tl.voice_events(e)
    for w in warns:
        ctx.log(f"WARN {w}")
    tl.plan_pieces(e)  # raises if a shot is too short for its transitions
    plan = {"starts": st, "total": tl.total(e), "frames": tl.total_frames(e)}
    e.out.mkdir(parents=True, exist_ok=True)
    (e.out / "plan.json").write_text(json.dumps(plan))
    ctx.log(f"total {plan['total']:.2f}s, {plan['frames']} frames")
    return plan


def _elevenlabs_key() -> str:
    key = os.environ.get("ELEVENLABS_API_KEY", "")
    env = REPO_ROOT / ".env"
    if not key and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ELEVENLABS_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("\"'")
    if not key:
        raise RuntimeError("ELEVENLABS_API_KEY is not set (environment or video-editor/.env)")
    return key


def stage_voice(ctx: Ctx, scenes: set[int] | None = None) -> int:
    """Generate missing scene voice files with ElevenLabs (paid). ``scenes`` forces those again."""
    from video_editor_pipelines.footage_edit.captions import narration_scenes

    e = ctx.edit
    if e.tts is None:
        raise ValueError("the edit has no 'tts' section (voice_id, model)")
    texts = narration_scenes(e.path(e.narration).read_text(encoding="utf-8"))
    nums = sorted(texts)
    chars = 0
    for idx, sc in enumerate(nums):
        out = e.voice_path(sc)
        if out.exists() and sc not in (scenes or set()):
            continue
        prev = texts[nums[idx - 1]] if idx else ""
        nxt = texts[nums[idx + 1]] if idx + 1 < len(nums) else ""
        t = e.tts
        body = json.dumps(
            {
                "text": texts[sc],
                "model_id": t.model,
                "language_code": e.language,
                "previous_text": prev,
                "next_text": nxt,
                "voice_settings": {
                    "stability": t.stability,
                    "similarity_boost": t.similarity_boost,
                    "style": t.style,
                    "use_speaker_boost": True,
                    "speed": t.speed,
                },
            }
        ).encode()
        req = urllib.request.Request(  # noqa: S310 - fixed https endpoint
            f"https://api.elevenlabs.io/v1/text-to-speech/{t.voice_id}?output_format=mp3_44100_128",
            data=body,
            method="POST",
            headers={
                "xi-api-key": _elevenlabs_key(),
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
        )
        with urllib.request.urlopen(req, timeout=300) as r:  # noqa: S310
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(r.read())
        chars += len(texts[sc])
        ctx.log(f"voice: scene {sc}: {len(texts[sc])} chars -> {out.name}")
    ctx.log(f"voice: {chars} chars billed this run")
    return chars


def stage_pauses(ctx: Ctx, min_silence: float = 0.35) -> dict[int, list[tuple[float, float]]]:
    """Pauses (start, end) in each scene voice file: natural chunk boundaries for ``vo`` anchors."""
    e = ctx.edit
    out: dict[int, list[tuple[float, float]]] = {}
    scenes = sorted({v.scene for s in e.shots for v in s.vo}) or sorted(
        int(m.group(1)) for p in e.path(e.voice_dir).glob("*") if (m := re.search(r"(\d+)", p.stem))
    )
    for sc in scenes:
        f = e.voice_path(sc)
        if not f.exists():
            continue
        r = run_ffmpeg(
            [
                "ffmpeg",
                "-hide_banner",
                "-i",
                str(f),
                "-af",
                f"silencedetect=noise=-35dB:d={min_silence}",
                "-f",
                "null",
                "-",
            ]
        )
        starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
        ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
        out[sc] = list(zip(starts, ends, strict=False))
        ctx.log(f"scene {sc}: " + "  ".join(f"{a:.2f}-{b:.2f}" for a, b in out[sc]))
    return out


# ---------------------------------------------------------------- driver
def run_edit(
    edit: Edit, stages: list[str] | None = None, preview: bool = False, log: Log = print
) -> Path | None:
    """Run ``stages`` (default: all of :data:`STAGES`) and return the final video path if muxed."""
    ctx = Ctx(edit, preview, log)
    final = None
    for s in stages or list(STAGES):
        t0 = time.perf_counter()
        if s == "plan":
            stage_plan(ctx)
        elif s == "gfx":
            wrote = ensure_graphics(edit)
            log(f"gfx: {len(wrote)} generated")
        elif s == "segments":
            stage_segments(ctx)
        elif s == "video":
            stage_video(ctx)
        elif s == "audio":
            stage_audio(ctx)
        elif s == "captions":
            stage_captions(ctx)
        elif s == "mux":
            final = stage_mux(ctx)
        elif s == "voice":
            stage_voice(ctx)
        elif s == "pauses":
            stage_pauses(ctx)
        else:
            raise ValueError(f"unknown stage {s!r}")
        log(f"[time] {s}: {time.perf_counter() - t0:.1f}s")
    return final
