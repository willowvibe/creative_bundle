"""Build the nuts & dry fruits laddu video from the raw Pixel footage.

Stages (each cached in out/; delete a file to redo it):
  segments  one 1080p30 clip per edit-list entry, on the GPU (NVDEC decode, libplacebo zoom + grade, NVENC),
            with its labels / step pill / title / list chips burned in (timed from the absolute timeline)
  video     assemble: re-encode each segment's body and each short transition (xfade of tail + head) as its
            own piece, then stream-copy concat — no 46-input graph (was 13-14 min and 14 GB RAM)
  audio     kitchen sound per segment (1x audio under sped-up shots), voice chunks, music bed, SFX, -14 LUFS
  mux       watermark + audio -> ./nuts-laddu.mp4 (final cut); captions -> ./nuts-laddu.te.srt
Kept in out/ for fast partial rebuilds: seg/ (segments), video.mp4 (assembled picture), aud/ + mix.wav.

The timeline is frame-exact: every segment has `frames` frames and every transition a whole number of frames.
Usage: python3 build.py [--only segments|video|audio|captions|mux|plan] [--preview]   (--preview: 540p)
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = Path("/home/harish/Videos/nuts and dry fruits laddu")
OUT = HERE / "out"
SEG = OUT / "seg"
GFX = HERE / "gfx"
VOICE = HERE / "audio"
CORE_SFX = HERE.parents[3] / "video-editor/packages/core/src/video_editor_core/assets/sfx"
MUSIC = HERE.parents[3] / "video-editor/assets/music/default.mp3"
FPS = 30
W, H = 1920, 1080
GRADE = "eq=contrast=1.06:saturation=1.12:gamma=0.98,colorbalance=rs=0.03:gs=0.0:bs=-0.04:rm=0.02:bm=-0.02"

CLIPS = sorted(RAW.glob("PXL_*.mp4"))          # clip N (1-based) = CLIPS[N-1], recording order
PORTRAIT = {7, 9, 24}                          # stored rotated; upright frame is 2160x3840


def clip(n: int) -> Path:
    return CLIPS[n - 1]


def photo(stamp: str) -> Path:
    return next(RAW.glob(f"PXL_20260609_{stamp}*.jpg"))


@dataclass
class Seg:
    src: int | str               # clip number, or photo stamp ("122139")
    t0: float = 0.0              # source in (s)
    t1: float = 0.0              # source out (s); photos: output duration
    speed: float = 1.0
    zoom: str = ""               # "" | push | pull | punch
    focus: tuple = (0.5, 0.5)    # punch/push target (fraction of frame)
    trans: str = "dis"           # transition INTO this segment: cut | dis | whip | flash | fade
    label: str = ""              # ingredient label PNG name (gfx/label_<x>.png)
    label_at: float = 0.5
    step: int = 0                # step pill number shown at this segment's start
    ycrop: float = 0.5           # portrait: vertical centre of the 16:9 crop
    vo: list = field(default_factory=list)   # [(scene, file_t0, file_t1, offset_in_seg)]
    title: bool = False
    kit: tuple = ()              # kitchen sound from another (clip, t0) instead of this shot's own

    @property
    def frames(self) -> int:
        raw = self.t1 if isinstance(self.src, str) else (self.t1 - self.t0) / self.speed
        return max(int(round(raw * FPS)), 2)

    @property
    def dur(self) -> float:
        return self.frames / FPS


#: transition INTO a segment: (xfade kind, length in frames). Whole frames keep the timeline exact.
TRANS = {"cut": ("fade", 1), "dis": ("fade", 9), "whip": ("slideleft", 10),
         "flash": ("fadewhite", 9), "fade": ("fadeblack", 21)}


def tframes(i: int) -> int:
    """Frames of the transition into segment i (0 for the first)."""
    return TRANS[EDL[i].trans][1] if 0 < i < len(EDL) else 0

# Voice chunk boundaries come from silencedetect on audio/sNN.mp3 (see script.md notes).
EDL: list[Seg] = [
    # 1 Hook
    Seg(38, 0.5, 6.5, 1.0, "push", (0.5, 0.5), "cut", title=True, vo=[(1, 0, 10.45, 0.5)]),
    Seg(39, 8.0, 24.0, 2.5, "", trans="cut"),
    # 2 All ingredients (list chips are timed in OVERLAYS)
    Seg(20, 13.5, 18.1, 1.0, "push", trans="flash", vo=[(2, 0, 14.84, 0.3)]),
    Seg(24, 0.0, 6.6, 1.0, "push", ycrop=0.5),
    Seg(25, 0.5, 6.0, 1.0, ""),
    # 3 Almonds
    Seg(1, 3.0, 7.5, 1.5, "", trans="whip", step=1, vo=[(3, 0, 3.97, 0.4)]),
    Seg(2, 3.5, 11.0, 1.5, "", label="almonds", label_at=1.0),
    Seg(3, 0.0, 8.0, 2.0, "push"),
    Seg(4, 1.0, 12.0, 2.5, "", vo=[(3, 4.49, 10.36, 0.3)]),
    Seg(5, 1.0, 11.0, 1.25, "punch", (0.6, 0.45)),
    Seg(17, 2.5, 14.0, 3.0, "", vo=[(3, 10.84, 13.42, 0.2)]),
    # 4 Dry roast one by one
    Seg(6, 0.3, 4.5, 1.0, "", trans="whip", step=2, vo=[(4, 0, 6.51, 0.3)]),
    Seg(6, 4.5, 18.0, 2.0, "", trans="cut", label="peanuts", label_at=0.3, vo=[(4, 6.9, 10.62, 2.9)]),
    Seg(7, 0.5, 10.0, 2.5, "", ycrop=0.42, vo=[(4, 11.07, 18.38, 0.4)]),
    Seg(7, 12.2, 16.2, 1.0, "", trans="cut", ycrop=0.55),
    Seg(8, 0.0, 15.5, 2.5, "", label="pumpkin_seeds", vo=[(4, 19.26, 20.6, 0.6)]),
    Seg(10, 3.5, 16.0, 2.5, "", label="sunflower_seeds", vo=[(4, 21.0, 22.09, 0.6)]),
    Seg(11, 0.0, 24.0, 5.0, "punch", (0.45, 0.5)),
    Seg(12, 0.0, 13.5, 2.0, "punch", (0.55, 0.5), label="chia_seeds", vo=[(4, 22.44, 25.92, 0.6)]),
    Seg(14, 1.5, 8.5, 1.5, ""),
    Seg(15, 0.0, 9.0, 1.5, "", label="cashews", vo=[(4, 26.63, 28.6, 0.6)]),
    Seg(16, 1.5, 5.5, 1.0, "", trans="cut"),
    Seg(19, 1.0, 12.0, 2.5, "", label="poha", vo=[(4, 28.93, 30.4, 0.6)]),
    Seg(21, 0.0, 14.5, 2.5, "", label="makhana", vo=[(4, 30.93, 35.99, 0.5)]),
    Seg(22, 0.0, 13.5, 3.0, "punch", (0.4, 0.5)),
    Seg(23, 3.5, 8.0, 1.0, "", trans="cut", vo=[(4, 36.49, 39.34, 0.4)]),
    # 5 Grind
    Seg(25, 5.0, 14.0, 2.0, "", trans="whip", step=3, vo=[(5, 0, 6.2, 0.4)]),
    Seg(27, 0.5, 9.5, 2.0, ""),
    Seg(26, 0.0, 4.5, 1.0, ""),
    Seg(28, 0.0, 5.5, 1.0, "punch", (0.5, 0.5), vo=[(5, 6.54, 9.49, 0.3)]),
    # 6 Black sesame
    Seg(29, 1.5, 10.5, 2.0, "", label="black_sesame", vo=[(6, 0, 3.52, 0.4)]),
    Seg(31, 2.5, 9.0, 1.5, "push"),
    # 7 Ghee + dry coconut
    Seg(32, 3.0, 9.0, 1.5, "", label="ghee", vo=[(7, 0, 3.86, 0.2)]),
    Seg(33, 3.5, 22.0, 3.5, "", label="dry_coconut"),
    Seg(34, 1.5, 8.0, 1.5, "", vo=[(7, 4.35, 8.16, 0.1)]),
    # 8 Jaggery
    Seg(35, 0.0, 6.0, 1.5, "", trans="whip", step=4, vo=[(8, 0, 5.22, 0.3)]),
    Seg(35, 9.0, 35.0, 4.0, "", label="jaggery", label_at=0.3),
    Seg(36, 0.0, 30.0, 4.0, "punch", (0.45, 0.5), vo=[(8, 5.64, 9.56, 0.5)]),
    # 9 Mix & shape
    Seg(36, 31.0, 37.0, 1.0, "", vo=[(9, 0, 3.97, 0.5)], kit=(36, 4.0)),   # raw has room speech
    Seg(36, 37.0, 82.0, 7.0, "push", trans="cut"),
    Seg(37, 1.0, 30.0, 3.0, "push", vo=[(9, 4.57, 11.41, 0.3)]),
    Seg(37, 40.0, 46.5, 1.3, ""),
    # 10 Ready + end card
    Seg("122139", 0, 3.8, zoom="push", trans="dis", vo=[(10, 0, 10.48, 0.3)]),
    Seg("122145", 0, 3.8, zoom="push"),
    Seg("121240", 0, 4.4, zoom="pull"),
    Seg("endcard", 0, 12.0, trans="fade"),
]

LIST_CHIPS = [  # (chip index, seconds after scene-2 voice start) from s02 pauses
    (0, 0.15), (1, 0.9), (2, 1.6), (3, 3.0), (4, 4.3),
    (5, 5.9), (6, 7.0), (7, 7.9), (8, 8.8), (9, 9.9),
    (10, 11.5), (11, 12.5),
]


def run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FAILED: {' '.join(cmd)[:400]}\n{r.stderr[-2500:]}")


# ---------------------------------------------------------------- segments
def zoom_expr(s: Seg, n: int) -> tuple[str, str, str]:
    """zoompan z/x/y expressions over n output frames (frame index `on`)."""
    p = f"min(on/{max(n - 1, 1)},1)"
    fx, fy = s.focus
    if s.zoom == "push":
        z = f"1+0.07*{p}"
    elif s.zoom == "pull":
        z = f"1.10-0.10*{p}"
    elif s.zoom == "punch":       # eased 0.45 s punch-in to 1.45x, then a slow drift
        q = "min(on/13,1)"
        z = f"1+0.45*({q}*{q}*(3-2*{q}))+0.04*{p}"
    else:
        return "1", "0", "0"
    x = f"max(0,min(iw-iw/zoom,iw*{fx}-iw/zoom/2))"
    y = f"max(0,min(ih-ih/zoom,ih*{fy}-ih/zoom/2))"
    return z, x, y


def placebo_crop(s: Seg) -> str:
    """libplacebo crop options (evaluated per frame, `t` in seconds) for the segment's zoom."""
    D = max(s.dur - 1 / FPS, 1 / FPS)
    p = f"min(t/{D:.3f},1)"
    if s.zoom == "push":
        z = f"(1+0.07*{p})"
    elif s.zoom == "pull":
        z = f"(1.10-0.10*{p})"
    elif s.zoom == "punch":
        q = "min(t/0.433,1)"
        z = f"(1+0.45*({q}*{q}*(3-2*{q}))+0.04*{p})"
    else:
        return ""
    fx, fy = s.focus
    return (f"crop_w='iw/{z}':crop_h='ih/{z}':crop_x='max(0,min(iw-cw,iw*{fx}-cw/2))':"
            f"crop_y='max(0,min(ih-ch,ih*{fy}-ch/2))':")


#: one encoder setting for segments and assembly pieces, so pieces stream-copy concat cleanly
ENC = ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "17", "-b:v", "0", "-g", "30", "-bf", "0",
       "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "15360", "-an"]


def seg_overlays(i: int) -> list[tuple[str, float, float]]:
    """Overlays touching segment i, in the segment's local time."""
    st = timeline()
    s0, s1 = st[i], st[i] + EDL[i].dur
    return [(png, t0 - s0, t1 - s0) for png, t0, t1 in overlays() if t1 > s0 and t0 < s1]


def overlay_graph(base: str, first_input: int, dur: float, ovs, w: int):
    """Inputs + filter steps that burn `ovs` (png, a, b in local seconds) onto stream `base`."""
    inputs, fc, prev = [], [], base
    for j, (png, a, b) in enumerate(ovs):
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(GFX / png)]
        k = first_input + j
        f = [f"scale={w}:-1", "format=rgba"]
        if a > 0:
            f.append(f"fade=in:st={a:.3f}:d=0.25:alpha=1")
        if b - 0.25 < dur:
            f.append(f"fade=out:st={max(b - 0.25, 0):.3f}:d=0.25:alpha=1")
        fc.append(f"[{k}:v]{','.join(f)}[o{j}]")
        rise = int(30 * w / W)
        fc.append(f"[{prev}][o{j}]overlay=x=0:y='{rise}*max(0,1-(t-({a:.3f}))/0.3)':"
                  f"enable='between(t,{max(a, 0):.3f},{b:.3f})':eof_action=pass[ov{j}]")
        prev = f"ov{j}"
    return inputs, fc, prev


def render_segment(i: int, s: Seg, preview: bool) -> Path:
    out = SEG / f"{i:02d}.mp4"
    if out.exists():
        return out
    n = s.frames
    w, h = (960, 540) if preview else (W, H)
    z, x, y = zoom_expr(s, n)
    zp = f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={w}x{h}:fps={FPS}"
    if s.src == "endcard":
        bg = photo("122145")
        vf = (f"scale=3840:2880,crop=3840:2160,boxblur=40:3,eq=brightness=-0.22:saturation=0.8,{GRADE},"
              f"scale={w}:{h},format=yuv420p")
        cmd = ["ffmpeg", "-y", "-loop", "1", "-t", f"{s.dur}", "-i", str(bg), "-i", str(GFX / "endcard_text.png"),
               "-filter_complex", f"[0]{vf},fps={FPS}[b];[1]scale={w}:{h}[t];[b][t]overlay,format=yuv420p",
               "-t", f"{s.dur}"]
    elif isinstance(s.src, str):
        vf = f"scale=3840:2880,crop=3840:2160,{GRADE},{zp},format=yuv420p"
        cmd = ["ffmpeg", "-y", "-loop", "1", "-framerate", f"{FPS}", "-t", f"{s.dur}", "-i", str(photo(s.src)),
               "-filter_complex", f"[0:v]{vf}[b0]"]
    else:
        pre = f"crop=2160:1215:0:(ih-1215)*{s.ycrop}," if s.src in PORTRAIT else ""
        # GPU: NVDEC decode; libplacebo does the per-frame zoom crop, the 4K->1080p scale and most of the grade;
        # the warm colorbalance runs on the small 1080p frame. tpad holds the last frame if the source runs
        # out, so every segment has exactly n frames.
        vf = (f"{pre}setpts=(PTS-STARTPTS)/{s.speed},fps={FPS},"
              f"libplacebo=w={w}:h={h}:{placebo_crop(s)}contrast=1.06:saturation=1.12:gamma=0.98:format=yuv420p,"
              f"colorbalance=rs=0.03:gs=0.0:bs=-0.04:rm=0.02:bm=-0.02,tpad=stop_mode=clone:stop=30")
        cmd = ["ffmpeg", "-y", "-init_hw_device", "vulkan", "-hwaccel", "cuda", "-ss", f"{s.t0}",
               "-t", f"{s.t1 - s.t0 + 0.2}", "-i", str(clip(s.src)), "-filter_complex", f"[0:v]{vf}[b0]"]
    if s.src == "endcard":
        run(cmd + ENC + ["-frames:v", str(n), str(out)])
        return out
    # burn this segment's overlays (labels, step pill, title, list chips) in
    ins, fc, last = overlay_graph("b0", 1, s.dur, seg_overlays(i), w)
    graph = cmd[cmd.index("-filter_complex") + 1]
    cmd = cmd[:cmd.index("-filter_complex")] + ins + ["-filter_complex",
                                                      ";".join([graph, *fc, f"[{last}]format=yuv420p[vout]"]),
                                                      "-map", "[vout]"]
    run(cmd + ENC + ["-frames:v", str(n), str(out)])
    return out


def stage_segments(preview: bool) -> None:
    SEG.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:   # 4 NVENC/NVDEC sessions fit the 4 GB laptop GPU
        list(ex.map(lambda a: render_segment(a[0], a[1], preview), enumerate(EDL)))
    print(f"segments: {len(EDL)} ready")


# ---------------------------------------------------------------- timeline
def timeline() -> list[float]:
    """Start time of each segment on the output timeline (transition overlaps shorten it); frame-exact."""
    starts, f = [], 0
    for i, s in enumerate(EDL):
        f -= tframes(i)
        starts.append(f / FPS)
        f += s.frames
    return starts


def total_frames() -> int:
    return sum(s.frames for s in EDL) - sum(tframes(i) for i in range(len(EDL)))


def total() -> float:
    return total_frames() / FPS


def voice_events() -> list[tuple[float, int, float, float]]:
    st = timeline()
    ev = [(st[i] + off, sc, a, b) for i, s in enumerate(EDL) for sc, a, b, off in s.vo]
    ev.sort()
    for (t, sc, a, b), nxt in zip(ev, ev[1:]):
        if t + (b - a) > nxt[0] - 0.15:
            print(f"WARN voice overlap: scene {sc} chunk ends {t + b - a:.2f} > next {nxt[0]:.2f}")
    return ev


def overlays() -> list[tuple[str, float, float]]:
    """(png, t_in, t_out) on the output timeline."""
    st, ov = timeline(), []
    for i, s in enumerate(EDL):
        end = st[i] + s.dur
        if s.title:
            ov.append(("title.png", st[i] + 0.3, st[i + 1] + EDL[i + 1].dur - 0.4))
        if s.label:
            ov.append((f"label_{s.label}.png", st[i] + s.label_at, end - 0.2))
        if s.step:
            ov.append((f"step_{s.step}.png", st[i] + 0.4, st[i] + 4.4))
    v2 = next(t for t, sc, a, b in voice_events() if sc == 2)
    s2_end = v2 + 15.2
    ov.append(("list_panel.png", v2 - 0.3, s2_end))
    for k, at in LIST_CHIPS:
        ov.append((f"list_{k:02d}.png", v2 + at, s2_end))
    return ov


def stage_video(preview: bool) -> Path:
    """Assemble without a big graph: body pieces (segment minus its transition overlaps) and transition pieces
    (xfade of the outgoing tail and incoming head), all encoded alike, then stream-copy concat."""
    out = OUT / ("video_preview.mp4" if preview else "video.mp4")
    P = OUT / ("pieces_preview" if preview else "pieces")
    P.mkdir(parents=True, exist_ok=True)
    n = len(EDL)
    seg = [SEG / f"{i:02d}.mp4" for i in range(n)]
    jobs, order = [], []
    for i in range(n):
        if i:
            d = tframes(i)
            kind = TRANS[EDL[i].trans][0]
            a0 = EDL[i - 1].frames - d
            f = P / f"t{i:02d}.mp4"
            jobs.append(["ffmpeg", "-y", "-i", str(seg[i - 1]), "-i", str(seg[i]), "-filter_complex",
                         f"[0:v]trim=start_frame={a0},setpts=PTS-STARTPTS,settb=AVTB,fps={FPS}[a];"
                         f"[1:v]trim=end_frame={d},setpts=PTS-STARTPTS,settb=AVTB,fps={FPS}[b];"
                         f"[a][b]xfade=transition={kind}:duration={d / FPS:.4f}:offset=0,format=yuv420p[v]",
                         "-map", "[v]", *ENC, "-frames:v", str(d), str(f)])
            order.append(f)
        b0, b1 = tframes(i), EDL[i].frames - tframes(i + 1)
        f = P / f"b{i:02d}.mp4"
        jobs.append(["ffmpeg", "-y", "-hwaccel", "cuda", "-i", str(seg[i]), "-vf",
                     f"trim=start_frame={b0}:end_frame={b1},setpts=PTS-STARTPTS,format=yuv420p",
                     *ENC, "-frames:v", str(b1 - b0), str(f)])
        order.append(f)
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(run, jobs))
    lst = P / "list.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in order))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)])
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v",
                              "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(out)],
                             capture_output=True, text=True).stdout.strip() or 0)
    flag = "" if got == total_frames() else f"  WARN expected {total_frames()} frames"
    print(f"video: {out.name} {got} frames ({got / FPS:.2f}s) from {len(order)} pieces{flag}")
    return out


# ---------------------------------------------------------------- audio
def stage_audio() -> Path:
    AUD = OUT / "aud"
    AUD.mkdir(exist_ok=True)
    st, T = timeline(), total()
    # kitchen sound per segment
    parts = []
    for i, s in enumerate(EDL):
        if isinstance(s.src, str):
            continue
        f = AUD / f"k{i:02d}.wav"
        if not f.exists() and s.kit:
            run(["ffmpeg", "-y", "-ss", f"{s.kit[1]}", "-t", f"{s.dur}", "-i", str(clip(s.kit[0])),
                 "-af", "aresample=48000", "-ac", "2", str(f)])
        if not f.exists():
            if s.speed <= 1.5:   # atempo keeps pitch
                af = f"atempo={s.speed}" if s.speed != 1 else "anull"
                run(["ffmpeg", "-y", "-ss", f"{s.t0}", "-t", f"{s.t1 - s.t0}", "-i", str(clip(s.src)),
                     "-af", f"{af},aresample=48000", "-ac", "2", str(f)])
            else:                # sped-up picture: the same clip's sound at 1x, from the start of the range
                run(["ffmpeg", "-y", "-ss", f"{s.t0}", "-t", f"{s.dur}", "-i", str(clip(s.src)),
                     "-af", "aresample=48000", "-ac", "2", str(f)])
        parts.append((f, st[i], s.dur))
    inputs, fc, mix = [], [], []
    for j, (f, t, d) in enumerate(parts):
        inputs += ["-i", str(f)]
        ms = int(t * 1000)
        fc.append(f"[{j}:a]atrim=0:{d:.3f},afade=t=in:d=0.12,afade=t=out:st={max(d - 0.2, 0):.3f}:d=0.2,"
                  f"adelay={ms}|{ms}[k{j}]")
        mix.append(f"[k{j}]")
    n = len(parts)
    fc.append(f"{''.join(mix)}amix=inputs={n}:normalize=0:dropout_transition=0,"
              f"highpass=f=90,afftdn=nr=10:nf=-50,dynaudnorm=f=400:g=25:m=6,volume=-20dB[kit]")
    # voice
    vlab = []
    for j, (t, sc, a, b) in enumerate(voice_events()):
        inputs += ["-i", str(VOICE / f"s{sc:02d}.mp3")]
        k = n + j
        ms = int(t * 1000)
        fc.append(f"[{k}:a]aresample=48000,atrim={a}:{b + 0.08},asetpts=PTS-STARTPTS,"
                  f"afade=t=out:st={b - a:.3f}:d=0.08,adelay={ms}|{ms},volume=1.0[v{j}]")
        vlab.append(f"[v{j}]")
    nv = len(vlab)
    fc.append(f"{''.join(vlab)}amix=inputs={nv}:normalize=0,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:"
              f"attack=5:release=120,apad=whole_dur={T:.2f}[voice]")
    fc.append("[voice]asplit=3[vo][sc1][sc2]")
    # music bed: loop, quiet, ducked under voice
    m = n + nv
    inputs += ["-stream_loop", "-1", "-i", str(MUSIC)]
    ec = st[-1]   # end card start: no voice there, so lift the bed ~7 dB
    fc.append(f"[{m}:a]aresample=48000,atrim=0:{T:.2f},volume=-19dB,"
              f"volume='if(gte(t,{ec:.2f}),2.3,1)':eval=frame,afade=t=in:d=1.5,"
              f"afade=t=out:st={T - 3:.2f}:d=3[mus]")
    fc.append("[mus][sc1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[musd]")
    fc.append("[kit][sc2]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=300[kitd]")
    # SFX: pop on labels/chips/steps, swoosh on whips and flash
    sfx, sl = [], []
    for png, t0, _ in overlays():
        if png in ("list_panel.png", "watermark.png"):
            continue
        sfx.append(("pop.wav", t0, -22 if png.startswith("list_") else -11))
    for i, s in enumerate(EDL):
        if s.trans in ("whip", "flash"):
            sfx.append(("swoosh.wav", st[i] - 0.15, -12))
    for j, (name, t, vol) in enumerate(sfx):
        inputs += ["-i", str(CORE_SFX / name)]
        k = m + 1 + j
        ms = max(int(t * 1000), 0)
        fc.append(f"[{k}:a]aresample=48000,volume={vol}dB,adelay={ms}|{ms}[s{j}]")
        sl.append(f"[s{j}]")
    fc.append(f"{''.join(sl)}amix=inputs={len(sl)}:normalize=0[sfx]")
    fc.append(f"[vo][kitd][musd][sfx]amix=inputs=4:normalize=0,atrim=0:{T:.2f}[mix]")
    pre = OUT / "mix_pre.wav"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[mix]", "-ac", "2", "-ar", "48000",
         str(pre)])
    # gain to -14 LUFS + limiter (predictable, per phone-vlog-edit notes)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    out = OUT / "mix.wav"
    run(["ffmpeg", "-y", "-i", str(pre), "-af", f"volume={-14.0 - lufs + 0.3:.2f}dB,alimiter=limit=0.89:level=false",
         str(out)])
    print(f"audio: pre {lufs:.1f} LUFS -> mix.wav")
    return out


# ---------------------------------------------------------------- captions + mux
def narration_sentences(scene: int) -> list[str]:
    md = (HERE / "narration.md").read_text()
    block = re.split(r"^## Scene \d+.*$", md, flags=re.M)[scene]
    text = re.search(r"^narration: \|\n((?:  .*\n?)+)", block, flags=re.M).group(1)
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", " ".join(text.split())) if s.strip()]


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def stage_captions() -> Path:
    """Assign each sentence to the voice chunk its midpoint falls in, then spread a chunk's sentences
    over that chunk by character length (chunks were cut at pauses, so they hold whole sentences)."""
    by_scene: dict[int, list] = {}
    for t, sc, a, b in voice_events():
        by_scene.setdefault(sc, []).append((t, a, b))
    cues = []
    for sc, chunks in by_scene.items():
        sents = narration_sentences(sc)
        chars = sum(len(x) for x in sents)
        dur = sum(b - a for _, a, b in chunks)
        bounds, acc = [], 0.0
        for _, a, b in chunks:
            acc += (b - a) / dur
            bounds.append(acc)
        groups: list[list[str]] = [[] for _ in chunks]
        pos = 0.0
        for x in sents:
            mid = (pos + len(x) / 2) / chars
            pos += len(x)
            k = next(k for k, edge in enumerate(bounds) if mid <= edge + 1e-9)
            groups[k].append(x)
        for (t, a, b), g in zip(chunks, groups):
            if not g:
                continue
            gc = sum(len(x) for x in g)
            cur = t
            for x in g:
                d = (b - a) * len(x) / gc
                cues.append((cur, cur + d - 0.05, x))
                cur += d
    cues.sort()
    out = HERE / "nuts-laddu.te.srt"   # final captions live next to the final cut
    out.write_text("\n".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{x}\n" for i, (a, b, x) in enumerate(cues, 1)))
    print(f"captions: {len(cues)} cues")
    return out


def stage_mux(preview: bool) -> Path:
    v = OUT / ("video_preview.mp4" if preview else "video.mp4")
    # the final cut goes straight to the project folder (no duplicate in out/)
    out = OUT / "nuts-laddu_preview.mp4" if preview else HERE / "nuts-laddu.mp4"
    # channel watermark (owner rule 2026-12-04, every YouTube video) until the end card; applied here so it is
    # cheap to adjust without redoing the transition pass
    ec = timeline()[-1] + 0.35
    w = 960 if preview else W
    run(["ffmpeg", "-y", "-hwaccel", "cuda", "-i", str(v), "-i", str(OUT / "mix.wav"), "-loop", "1",
         "-i", str(GFX / "watermark.png"),
         "-filter_complex", f"[2:v]scale={w}:-1,format=rgba,fade=out:st={ec - 0.3:.2f}:d=0.3:alpha=1[wm];"
         f"[0:v][wm]overlay=0:0:shortest=1:enable='lte(t,{ec:.2f})',format=yuv420p[v]",
         "-map", "[v]", "-map", "1:a", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "19", "-b:v", "0",
         "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)])
    print("mux:", out)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["segments", "video", "audio", "captions", "mux", "plan"])
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    if a.preview:
        global SEG
        SEG = OUT / "seg_preview"
    stages = [a.only] if a.only else ["plan", "segments", "video", "audio", "captions", "mux"]
    for s in stages:
        t_start = time.perf_counter()
        if s == "plan":
            st = timeline()
            for i, (seg, t) in enumerate(zip(EDL, st)):
                print(f"{i:02d} {t:7.2f}  {seg.dur:5.2f}s  src={seg.src} {seg.trans:5s} {seg.zoom:5s} {seg.label}")
            voice_events()
            print(f"total {total():.1f}s")
            (OUT / "plan.json").parent.mkdir(exist_ok=True)
            (OUT / "plan.json").write_text(json.dumps({"starts": st, "total": total()}))
        elif s == "segments":
            stage_segments(a.preview)
        elif s == "video":
            stage_video(a.preview)
        elif s == "audio":
            stage_audio()
        elif s == "captions":
            stage_captions()
        elif s == "mux":
            stage_mux(a.preview)
        print(f"[time] {s}: {time.perf_counter() - t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
