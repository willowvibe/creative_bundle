"""Assemble కరెంట్ పోయింది episode 1 (from the pilot's assembler): clips + voices + SFX + music -> 1080p24 master, Telugu .te.srt sidecar.

usage: python3 assemble.py [vN]          -> cut/karent-poyindi_<vN>.mp4 (+ .te.srt, timeline.json)
Motion slots are trimmed to the ~5-s clips (agy pacing note, owner OK 2026-12-03). Speaking clips carry their own line
(H3 output with the original ElevenLabs slice laid back). No burned captions; "AI చిత్రం" label on screen.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PILOT_AUDIO = "/mnt/data2/git_repos/creative_repos/video-projects/videos/2026-12-02/karent-poyindi-pilot/probe/audio"
CUT = HERE / "cut"
WORK = HERE / "work"
AUD = HERE / "audio"
VO = Path(PILOT_AUDIO)
W, H, FPS = 1920, 1080, 24

PILOT = "/mnt/data2/git_repos/creative_repos/video-projects/videos/2026-12-02/karent-poyindi-pilot/"
EPISODE = "/mnt/data2/git_repos/creative_repos/video-projects/videos/2026-12-03/karent-poyindi/"
# (id, source, seconds or None = source length, kind); v-ids follow shots.json (pilot shots reused, new motion added)
SHOTS = [
    ("v01", PILOT + "motion/final/s01.mp4", None, "motion"),
    ("v02", PILOT + "probe/clips/s02.mp4", None, "speak"),
    ("v03", PILOT + "probe/clips/s03.mp4", None, "speak"),
    ("v04", EPISODE + "motion/v04.mp4", None, "motion"),
    ("v05", EPISODE + "motion/v05.mp4", None, "motion"),
    ("v06", PILOT + "motion/final/s04.mp4", None, "motion"),
    ("v07", PILOT + "motion/final/s05.mp4", None, "motion"),
    ("v08", EPISODE + "motion/v08.mp4", None, "motion"),
    ("v09", PILOT + "motion/final/s06.mp4", None, "motion"),
    ("v10", EPISODE + "motion/v10_rev.mp4", None, "motion"),  # v2: Wan dropped the appadam back in; reversed it lifts it out
    ("v11", EPISODE + "motion/v11.mp4", None, "motion"),
    ("v12", PILOT + "probe/clips/s07.mp4", None, "speak"),
    ("v13", EPISODE + "motion/v13.mp4", None, "motion"),
    ("v14", EPISODE + "motion/v14.mp4", None, "motion"),
    ("v15", EPISODE + "motion/v15.mp4", None, "motion"),
    ("v16", PILOT + "stills/picks/s08.webp", 8.0, "move"),  # v3: breathing room, keeps the episode over 3:00
    ("v17", EPISODE + "motion/v17.mp4", None, "motion"),
    ("v18", PILOT + "motion/final/s09.mp4", None, "motion"),
    ("v19", EPISODE + "motion/v19.mp4", 4.0, "motion"),  # v2: cut before the spoon refills
    ("v20", PILOT + "motion/final/s10.mp4", None, "motion"),
    ("v21", EPISODE + "motion/v21.mp4", 3.0, "motion"),  # v2: H3 froze after ~2.5 s
    ("v22", PILOT + "probe/clips/s11.mp4", None, "speak"),
    ("v23", PILOT + "probe/clips/s12.mp4", None, "speak"),
    ("v24", EPISODE + "motion/v24.mp4", None, "motion"),
    ("v26", PILOT + "motion/final/s13.mp4", None, "motion"),
    ("v25", EPISODE + "motion/v25_slow.mp4", None, "motion"),  # v3: 1.4x slower
    ("v27", EPISODE + "motion/v27.mp4", 2.0, "motion"),  # v2: cut before the floor artefact (both seeds go wrong after ~2.2 s)
    ("v28", PILOT + "motion/final/s14.mp4", None, "motion"),
    ("v29", EPISODE + "motion/v29_slow.mp4", None, "motion"),  # v3: 1.3x slower
    ("v30", EPISODE + "motion/v30.mp4", None, "motion"),
    ("v31", PILOT + "motion/final/s15.mp4", None, "motion"),
    ("v32", EPISODE + "motion/v32.mp4", None, "motion"),
    ("v33", EPISODE + "motion/v33.mp4", 24.0, "motion"),  # v2: new still matching v32 (sheet, Chinna asleep), 15-s H3 motion, last frame held
]
BLACKOUT_AT = 2.5  # v01: the power cut
BULB = (668, 128, 140, 160)  # v01 bulb glass + glow at 1080p after the 10% crop
CROP = {"v08": 0.84}  # v4: v08's camera drift brings the Flow sparkle into the 10% margin
END_CARD = 15.2    # v33: end card from here to the end

# off-screen voices: (file in pilot probe/audio, shot, offset s, speaker, text)
OFFSCREEN = [
    ("s01_both", "v01", 2.55, "చిన్నా + బుజ్జి", "అయ్యో!"),
    ("s15", "v31", 2.3, "చిన్నా", "అప్పుడే వచ్చేసిందా…"),
    ("s16", "v33", 0.6, "", "అప్పట్లో కరెంట్ పోతే కష్టం అనుకునేవాళ్ళం కాదు… మేడ మీద వెన్నెల, లాంతరు వెలుగులో అమ్మ చేతి "
                           "పప్పన్నం, ఆవకాయ. మీ చిన్నప్పుడు కరెంట్ పోతే ఇంట్లో ఏం చేసేవాళ్ళు? కామెంట్స్‌లో చెప్పండి."),
]
# speaking shots: shot -> (pilot audio id, speaker, text)
SPEAK_TEXT = {
    "v02": ("s02", "చిన్నా", "అమ్మా! కరెంట్ పోయింది!"),
    "v03": ("s03", "అమ్మ", "అరవొద్దు చిన్నా, ఆ లాంతరు తీసుకురా. అగ్గిపెట్టె అక్కడే ఉందిలే."),
    "v12": ("s07", "నాన్న", "లోపల మహా ఉక్కపోతగా ఉంది. రండి, మేడ మీదకి పోదాం."),
    "v22": ("s11", "బుజ్జి", "అమ్మా, చూడు! అన్నయ్య నా అప్పడం లాక్కున్నాడు!"),
    "v23": ("s12", "అమ్మ", "సరే సరే, గొడవ పడకండి. ఇద్దరూ చెరో సగం తినేయండి."),
}
# SFX: (file, shot, offset, length or None, target LUFS) — owner: more sound, less talk
SFX = [
    ("fan_hum", "v01", 0.0, BLACKOUT_AT, -30),
    ("power_off", "v01", BLACKOUT_AT - 0.1, 1.2, -26),
    ("stove_hiss", "v01", BLACKOUT_AT + 0.6, None, -37),  # v2: room tone after the cut
    ("stove_hiss", "v03", 0.0, None, -34),
    ("stove_hiss", "v04", 0.0, None, -36),
    ("dog_far", "v04", 1.5, None, -34),
    ("match", "v05", 0.3, None, -25),
    ("stove_pump", "v07", 0.4, None, -34),
    ("stove_hiss", "v07", 2.0, 3.0, -32),
    ("popu", "v08", 0.2, None, -26),
    ("sizzle", "v09", 0.0, None, -28),
    ("oil_drip", "v10", 0.3, None, -28),
    ("stove_hiss", "v10", 0.0, None, -36),
    ("crunch", "v11", 2.65, None, -27),  # v2: on the bite (agy: 1 s early)
    ("stairs", "v13", 0.0, 5.0, -33),  # v2: softer, runs the whole climb
    ("splash_hiss", "v14", 0.4, None, -27),
    ("mat_unroll", "v15", 0.2, 1.25, -28),  # v2: unroll only; the jug clank came 3 s early
    ("dog_far", "v16", 2.5, None, -36),
    ("radio_far", "v17", 0.0, 5.4, -41),  # v2: distant, no bleed into v18
    ("kids_far", "v17", 0.8, 4.6, -39),
    ("cycle_bell", "v17", 2.8, None, -36),
    ("ladle", "v18", 1.0, None, -28),
    ("chewing", "v21", 1.5, 1.4, -33),  # v2: softer, inside the moving part
    ("gasp_gulp", "v24", 0.1, 1.25, -27),  # v2: gasp on the face; the gulp came early, cut
    ("palm_fan", "v26", 0.0, None, -25),
    ("moths", "v25", 0.0, 7.0, -29),
    ("mosquito", "v27", 0.2, 1.8, -30),
    ("train_far", "v29", 0.0, 6.4, -29),
    ("hum", "v30", 0.0, None, -26),
    ("lights_on", "v31", 0.6, None, -28),
    ("sheet_flap", "v32", 0.4, None, -26),
]
CRICKETS = [("v01", "v13", -37), ("v13", None, -31)]  # v2: under v01 too, no dead silence after the cut  # kitchen after the cut: faint; stairs/roof onward: the night bed
MUSIC_FROM, MUSIC_LUFS = "v16", -28


def run(cmd: list) -> None:
    subprocess.run([str(c) for c in cmd], check=True)


def dur(p: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(p)], capture_output=True, text=True, check=True).stdout)


def lufs(p: Path) -> float:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    return float(m[-1]) if m else -70.0


def gained(src: Path, target: float, name: str, length: float | None = None, loop_to: float | None = None) -> Path:
    """A 48 kHz stereo copy at the target loudness (measured), trimmed or looped."""
    out = WORK / f"a_{name}.wav"
    pre = []
    if loop_to:
        pre = ["-stream_loop", "-1"]
    af = []
    if length or loop_to:
        L = length or loop_to
        af.append(f"atrim=0:{L:.3f},afade=t=out:st={max(0, L - 0.4):.3f}:d=0.4")
    tmp = WORK / f"t_{name}.wav"
    run(["ffmpeg", "-v", "error", "-y", *pre, "-i", src, "-af", ",".join(af + ["aresample=48000"]) or "anull",
         "-ac", "2", "-t", f"{(length or loop_to or dur(src)):.3f}", tmp])
    g = target - lufs(tmp)
    run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={g:.2f}dB", out])
    return out


def video_seg(sid: str, src: Path, seconds: float | None, kind: str) -> tuple[Path, float]:
    out = WORK / f"v_{sid}.mp4"
    c = CROP.get(sid, 0.90)
    fit = f"crop=iw*{c}:ih*{c}:0:0,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"  # v2: 10% off right/bottom hides the Flow sparkle and AI badge
    if kind == "move":
        n = int(seconds * FPS)
        # stills are cropped 4% (Flow sparkle), then a slow push-in
        vf = (f"crop=iw*0.90:ih*0.90:0:0,scale={W * 2}:{H * 2}:flags=lanczos,"
              f"zoompan=z='1+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}")
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-t", f"{seconds}", "-vf", vf, "-r", FPS,
             "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "17", out])
        return out, seconds
    src_len = dur(src)
    length = seconds or src_len
    vf = f"{fit},fps={FPS}"
    if length > src_len + 0.05:  # v2: hold the last frame (v33 under the end card)
        vf += f",tpad=stop_mode=clone:stop_duration={length - src_len:.3f}"
    if sid in ("s01", "v01"):  # power cut: drop to a dim blue at BLACKOUT_AT (two-frame flicker first) and the bulb goes out
        b = BLACKOUT_AT
        mask = WORK / "bulb_off.png"  # soft dark ellipse over the bulb and its glow (v2)
        from PIL import Image, ImageDraw, ImageFilter
        x, y, w, h = BULB
        im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((40, 40, w + 40, h + 40), fill=(14, 16, 24, 235))
        im.filter(ImageFilter.GaussianBlur(18)).save(mask)
        fc = (f"[0:v]{vf},eq=brightness='if(between(t,{b - 0.17},{b - 0.09}),-0.2,if(gte(t,{b}),-0.33,0))'"
              f":saturation='if(gte(t,{b}),0.55,1)':eval=frame[v];"
              f"[v][1:v]overlay=x={x - 40}:y={y - 40}:enable='gte(t,{b})'[o]")
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-loop", "1", "-i", mask, "-t", f"{length:.3f}",
             "-filter_complex", fc, "-map", "[o]", "-an", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "17", out])
        return out, length
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", f"{length:.3f}", "-vf", vf, "-an", "-pix_fmt", "yuv420p",
         "-c:v", "libx264", "-crf", "17", out])
    return out, length


def ts_srt(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def ts_ass(t: float) -> str:
    return f"{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}"


def voice_span(p: Path) -> tuple[float, float]:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "silencedetect=noise=-35dB:d=0.12", "-f",
                          "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    a = ends[0] if starts and starts[0] < 0.05 and ends else 0.0
    b = starts[-1] if starts and starts[-1] > a + 0.2 else dur(p)
    return a, b


def main() -> None:
    ver = (sys.argv[1:] or ["v1"])[0]
    CUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    # picture
    t, start, segs = 0.0, {}, []
    for sid, src, secs, kind in SHOTS:
        seg, length = video_seg(sid, Path(src), secs, kind)
        start[sid] = t
        segs.append(seg)
        t += length
    total = t
    (WORK / "vlist.txt").write_text("".join(f"file '{s}'\n" for s in segs))
    # captions sidecar + on-screen graphics (title, AI label, end card)
    cues = []
    for sid, (aid, who, text) in SPEAK_TEXT.items():
        a, b = voice_span(VO / f"{aid}.wav")
        cues.append((start[sid] + a, start[sid] + b, who, text))
    for f, sid, off, who, text in OFFSCREEN:
        a, b = voice_span(VO / f"{f}.wav")
        cues.append((start[sid] + off + a, start[sid] + off + b, who, text))
    cues.sort()
    srt = []
    for n, (a, b, who, text) in enumerate(cues, 1):
        srt.append(f"{n}\n{ts_srt(a)} --> {ts_srt(b + 0.25)}\n{(who + ': ') if who else ''}{text}\n")
    end_card = start["v33"] + END_CARD
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Noto Sans Telugu UI,120,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,3,5,60,60,0,1
Style: TitleSub,DejaVu Sans,40,&H004DD3FF,&H004DD3FF,&H00000000,&H00000000,1,0,0,0,100,100,2,0,1,2,1,5,60,60,0,1
Style: AI,Noto Sans Telugu UI,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,3,6,0,9,40,40,36,1
Style: End,Noto Sans Telugu UI,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,20,0,5,120,120,0,1
Style: EndSub,Noto Sans Telugu UI,46,&H004DD3FF,&H004DD3FF,&H00000000,&HB0000000,1,0,0,0,100,100,0,0,3,14,0,2,120,120,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{ts_ass(3.0)},{ts_ass(start['v02'] - 0.05)},Title,,0,0,0,,{{\\fad(400,300)\\pos({W // 2},{H // 2 - 30})}}కరెంట్ పోయింది
Dialogue: 0,{ts_ass(3.2)},{ts_ass(start['v02'] - 0.05)},TitleSub,,0,0,0,,{{\\fad(400,300)\\pos({W // 2},{H // 2 + 70})}}90s KITCHEN STORIES
Dialogue: 0,{ts_ass(0)},{ts_ass(total)},AI,,0,0,0,,AI చిత్రం
Dialogue: 1,{ts_ass(end_card)},{ts_ass(total)},End,,0,0,0,,{{\\fad(500,0)}}మీ చిన్నప్పుడు కరెంట్ పోతే ఏం చేసేవాళ్ళు?
Dialogue: 1,{ts_ass(end_card + 0.4)},{ts_ass(total)},EndSub,,0,0,0,,{{\\fad(500,0)}}కామెంట్స్‌లో చెప్పండి · సబ్‌స్క్రైబ్ చేయండి
"""
    (WORK / "gfx.ass").write_text(ass, encoding="utf-8")
    vid = WORK / "video.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", WORK / "vlist.txt", "-vf",
         f"ass={WORK / 'gfx.ass'}:shaping=complex,fade=t=in:st=0:d=0.4,fade=t=out:st={total - 1.0:.3f}:d=1.0",
         "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", vid])
    # audio elements: (file, absolute start s, bus)
    els = []
    for sid, _, _, kind in SHOTS:
        if kind == "speak":
            els.append((gained(VO / f"{SPEAK_TEXT[sid][0]}.wav", -19, f"vo_{sid}"), start[sid], "vo"))
    for f, sid, off, _, _ in OFFSCREEN:
        els.append((gained(VO / f"{f}.wav", -20 if f != "s16" else -19, f"vo_{f}"), start[sid] + off, "vo"))
    for i, (f, sid, off, length, target) in enumerate(SFX):
        els.append((gained(AUD / f"sfx_{f}.wav", target, f"fx{i}_{f}", length=length), start[sid] + off, "fx"))
    for i, (a, b, target) in enumerate(CRICKETS):
        t0, t1 = start[a], (start[b] if b else total)
        els.append((gained(AUD / "sfx_crickets.wav", target, f"cr{i}", loop_to=t1 - t0), t0, "fx"))
    m0 = start[MUSIC_FROM]
    mlen = total - m0
    music = gained(AUD / "music_bed.wav", MUSIC_LUFS, "music", loop_to=mlen)
    ins, parts = [], []
    for k, (f, at, bus) in enumerate(els):
        ins += ["-i", f]
        parts.append(f"[{k}:a]adelay={int(at * 1000)}:all=1,apad=whole_dur={total:.3f}[e{k}]")
    vo = [f"[e{k}]" for k, e in enumerate(els) if e[2] == "vo"]
    fx = [f"[e{k}]" for k, e in enumerate(els) if e[2] == "fx"]
    k = len(els)
    ins += ["-i", music]
    parts.append(f"[{k}:a]afade=t=in:st=0:d=2.5,afade=t=out:st={max(0, mlen - 2.5):.3f}:d=2.5,"
                 f"adelay={int(m0 * 1000)}:all=1,apad=whole_dur={total:.3f}[mus]")
    parts.append(f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0[vo]")
    parts.append("[vo]asplit=2[vo1][vokey]")
    parts.append(f"{''.join(fx)}amix=inputs={len(fx)}:normalize=0[fx]")
    parts.append("[mus][vokey]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[musd]")
    parts.append("[vo1][fx][musd]amix=inputs=3:normalize=0,afade=t=out:st=%.3f:d=1.0[mix]" % (total - 1.0))
    mix = WORK / "mix.wav"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(parts), "-map", "[mix]", "-t",
         f"{total:.3f}", "-ar", "48000", "-ac", "2", mix])
    # two-pass loudness to -14 LUFS / -1.5 dBTP
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mix), "-af",
                           "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true" + ",alimiter=limit=0.70:level=false")  # v3: limit at -2.5 dB so the AAC encode lands under -1.5 dBTP
    out = CUT / f"karent-poyindi-ep1_{ver}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", mix, "-map", "0:v", "-map", "1:a", "-af", ln, "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
    out.with_suffix(".te.srt").write_text("\n".join(srt), encoding="utf-8")
    (CUT / f"timeline_{ver}.json").write_text(json.dumps({"total": round(total, 3),
                                                          "start": {k: round(v, 3) for k, v in start.items()},
                                                          "end_card": round(end_card, 3)}, indent=1))
    print(out, f"{total:.2f} s")


if __name__ == "__main__":
    main()
