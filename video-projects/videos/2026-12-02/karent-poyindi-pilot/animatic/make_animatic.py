"""Silent animatic for the కరెంట్ పోయింది pilot: picked stills on the shots.json timeline.

Each still gets a slow push-in; s01 drops to dark at 2.5 s (the power cut) and s15 brightens at the end
(lights return). Dialogue from script.md is shown as Telugu subtitles at the planned times, plus a small
shot label. No voice: the temp read is added later. Run from anywhere:
    python3 make_animatic.py            -> animatic/animatic_v2.mp4 (1280x720, 25 fps)
"""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FPS, W, H = 25, 1280, 720

# (start s, end s, speaker, line) — lines are script v3 (locked 2026-12-03); times follow notes.md shot table
DIALOGUE = [
    (2.5, 4.5, "చిన్నా + బుజ్జి", "అయ్యో!"),
    (6.4, 9.6, "చిన్నా", "అమ్మా! కరెంట్ పోయింది!"),
    (10.3, 14.8, "అమ్మ", "అరవొద్దు చిన్నా, ఆ లాంతరు తీసుకురా. అగ్గిపెట్టె అక్కడే ఉందిలే."),
    (39.3, 43.8, "నాన్న", "లోపల మహా ఉక్కపోతగా ఉంది. రండి, మేడ మీదకి పోదాం."),
    (71.3, 75.8, "బుజ్జి", "అమ్మా, చూడు! అన్నయ్య నా అప్పడం లాక్కున్నాడు!"),
    (76.3, 81.6, "అమ్మ", "సరే సరే, గొడవ పడకండి. ఇద్దరూ చెరో సగం తినేయండి."),
    # v2 (agy): the groan comes after the lights start returning (s15 brightens from 99.0 s)
    (100.4, 103.6, "చిన్నా", "అప్పుడే వచ్చేసిందా…"),
    # v2 (agy): narration split by word count and done by 115.5 s, leaving a 4.5-s end-card hold
    (104.8, 107.8, "కథకుడు", "అప్పట్లో కరెంట్ పోతే కష్టం అనుకునేవాళ్ళం కాదు…"),
    (107.8, 111.4, "కథకుడు", "మేడ మీద వెన్నెల, లాంతరు వెలుగులో అమ్మ చేతి పప్పన్నం, ఆవకాయ."),
    (111.4, 115.5, "కథకుడు", "మీ చిన్నప్పుడు కరెంట్ పోతే ఇంట్లో ఏం చేసేవాళ్ళు? కామెంట్స్‌లో చెప్పండి."),
]
END_CARD = (115.5, 120.0, "మీ చిన్నప్పుడు కరెంట్ పోతే ఏం చేసేవాళ్ళు?", "సబ్‌స్క్రైబ్ చేయండి")


def ts(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(shots, path: Path) -> None:
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Line,Noto Sans Telugu UI,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,60,60,46,1
Style: Who,Noto Sans Telugu UI,26,&H004DD3FF,&H004DD3FF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,60,60,100,1
Style: End,Noto Sans Telugu UI,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,14,0,5,80,80,0,1
Style: EndSub,Noto Sans Telugu UI,34,&H004DD3FF,&H004DD3FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,0,2,80,80,170,1
Style: Tag,DejaVu Sans,20,&H00C0C0C0,&H00C0C0C0,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,1,0,7,18,18,14,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for a, b, who, line in DIALOGUE:
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Who,,0,0,0,,{who}")
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Line,,0,0,0,,{line}")
    a, b, head_line, sub = END_CARD
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},End,,0,0,0,,{{\\fad(400,0)}}{head_line}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},EndSub,,0,0,0,,{{\\fad(400,0)}}{sub}")
    t = 0.0
    for s in shots:
        ev.append(f"Dialogue: 0,{ts(t)},{ts(t + s['seconds'])},Tag,,0,0,0,,{s['id']}  {s['kind']}  {s['seconds']}s  · animatic v2, no voice")
        t += s["seconds"]
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def shot_clip(s, out: Path) -> None:
    n = int(s["seconds"] * FPS)
    src = ROOT / "stills" / "picks" / f"{s['id']}.webp"
    # crop 4% off right/bottom (Flow sparkle + AI badge), then a slow push-in
    zoom = f"zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    vf = f"crop=iw*0.96:ih*0.96:0:0,scale={W * 2}:{H * 2},{zoom}"
    if s["id"] == "s01":  # power cut at 2.5 s: drop to a dim blue
        vf += ",eq=brightness='if(gte(t,2.5),-0.32,0)':saturation='if(gte(t,2.5),0.55,1)':eval=frame"
    if s["id"] == "s15":  # lights return from 3.0 s (99.0 s overall), ramping over 2 s, before Chinna's groan
        vf += ",eq=brightness='if(gte(t,3),0.12*min(1,(t-3)/2),0)':eval=frame"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(src), "-t", str(s["seconds"]),
                    "-vf", vf, "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "20", str(out)],
                   check=True)


def main() -> None:
    shots = json.loads((ROOT / "shots.json").read_text(encoding="utf-8"))["shots"]
    work = HERE / "work"
    work.mkdir(exist_ok=True)
    clips = []
    for s in shots:
        c = work / f"{s['id']}.mp4"
        shot_clip(s, c)
        clips.append(c)
    (work / "list.txt").write_text("".join(f"file '{c}'\n" for c in clips))
    ass = work / "dialogue.ass"
    write_ass(shots, ass)
    out = HERE / "animatic_v2.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"),
                    "-f", "lavfi", "-t", str(sum(s["seconds"] for s in shots)), "-i", "anullsrc=r=48000:cl=stereo",
                    "-vf", f"ass={ass}:shaping=complex", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    main()
