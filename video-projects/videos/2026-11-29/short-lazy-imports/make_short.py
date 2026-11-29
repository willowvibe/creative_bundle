"""Python, decoded #1: the lazy-imports Short, cut from the Python 3.15 long video (v5 mix).

uv run python make_short.py   ->  out/lazy_short.mp4 (1080x1920, 30 fps) + out/lazy_short.en.srt

Layout: headline strip (result first) / zoomed editor+terminal crop / burned captions. No avatar on Shorts
(owner, 2026-11-29): the narration stays, the space goes to the code.
Times: SRC_OFFSET = 4.0 s channel intro in v5 (words.json timeline starts after it).
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
LONG = HERE.parent.parent / "2026-11-24" / "python-315-features"
SRC = LONG / "out" / "python315_v5.mp4"
WORDS = json.loads((LONG / "audio" / "words.json").read_text())
OUT = HERE / "out"
SRC_OFFSET = 4.0

# (start, end) on the words.json timeline: hook first (result), then the full explanation.
SEGMENTS = [(82.00, 84.90), (47.50, 88.90)]
END_HOLD = 1.3  # freeze the last frame with the "full video" line

W, H = 1080, 1920
NAVY, YELLOW, BLUE, WHITE = "#0E1220", "#FFD43B", "#4B8BBE", "#FFFFFF"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Source crop (1920x1080): editor + terminal, top-left.
CODE_CROP = (760, 730, 0, 60)       # w, h, x, y -> scaled to 1080 wide at y=CODE_Y
CODE_Y = 400
CODE_H = round(730 * 1080 / 760)    # 1037
CAP_Y = CODE_Y + CODE_H + 60        # caption top (above the Shorts UI at the bottom)


def headline() -> Path:
    img = Image.new("RGBA", (W, CODE_Y), NAVY)
    d = ImageDraw.Draw(img)
    f_small, f_big, f_mid = ImageFont.truetype(BOLD, 44), ImageFont.truetype(BOLD, 96), ImageFont.truetype(SANS, 46)
    d.text((W // 2, 120), "PYTHON 3.15", font=f_small, fill=BLUE, anchor="mm")
    d.text((W // 2, 220), "355 ms → 87 ms", font=f_big, fill=YELLOW, anchor="mm")
    d.text((W // 2, 320), "with one new keyword: lazy", font=f_mid, fill=WHITE, anchor="mm")
    p = OUT / "_headline.png"
    img.save(p)
    return p


def end_card() -> Path:
    img = Image.new("RGBA", (W, 200), (14, 18, 32, 235))
    d = ImageDraw.Draw(img)
    d.text((W // 2, 70), "All 6 Python 3.15 features", font=ImageFont.truetype(BOLD, 54), fill=YELLOW, anchor="mm")
    d.text((W // 2, 140), "full video linked below ↓", font=ImageFont.truetype(SANS, 44), fill=WHITE, anchor="mm")
    p = OUT / "_end.png"
    img.save(p)
    return p


def phrases() -> list[tuple[float, float, str]]:
    """Caption phrases (out-timeline seconds): ≤3 words, break on punctuation."""
    out, t0 = [], 0.0
    for a, b in SEGMENTS:
        ws = [w for w in WORDS if w[1] >= a - 0.01 and w[2] <= b + 0.05]
        group: list = []
        for i, w in enumerate(ws):
            group.append(w)
            last = i == len(ws) - 1
            if len(group) == 3 or w[0].endswith((".", ",", "?")) or last:
                text = " ".join(g[0] for g in group).replace("3 .15", "3.15").replace(" .15", ".15")
                out.append((t0 + group[0][1] - a, t0 + group[-1][2] - a, text.rstrip(",")))
                group = []
        t0 += b - a
    merged: list = []
    for s0, e0, t in out:
        if merged and len(t.split()) == 1 and s0 - merged[-1][1] < 0.4 and len(merged[-1][2].split()) < 4:
            ps, _, pt = merged.pop()
            merged.append((ps, e0, f"{pt} {t}"))
        else:
            merged.append((s0, e0, t))
    out = merged
    # close small gaps so captions don't flicker
    fixed = []
    for i, (s, e, t) in enumerate(out):
        nxt = out[i + 1][0] if i + 1 < len(out) else e + 0.3
        fixed.append((s, max(e, min(nxt, e + 0.35)), t))
    return fixed


def ts(t: float, sep: str) -> str:
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", sep) if sep == "," else f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_subs(ph) -> tuple[Path, Path]:
    srt = OUT / "lazy_short.en.srt"
    srt.write_text("".join(f"{i}\n{ts(s, ',')} --> {ts(e, ',')}\n{t}\n\n" for i, (s, e, t) in enumerate(ph, 1)))
    ass = OUT / "_captions.ass"
    style = ("Style: Cap,DejaVu Sans,80,&H00FFFFFF,&H00FFFFFF,&H00201210,&H00000000,1,0,0,0,100,100,0,0,1,6,0,"
             "8,60,60,{y},1")
    head = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
        "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
        "MarginV,Encoding\n" + style.format(y=CAP_Y) + "\n\n[Events]\n"
        "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    def colour(t: str) -> str:  # Python-yellow for the key terms
        for k in ("lazy", "355", "87", "four", "faster", "3.15"):
            t = " ".join(("{\\c&H3BD4FF&}" + w + "{\\c&HFFFFFF&}") if w.strip(".,").lower() == k else w for w in t.split())
        return t
    ass.write_text(head + "".join(f"Dialogue: 0,{ts(s, '.')},{ts(e, '.')},Cap,,0,0,0,,{colour(t)}\n" for s, e, t in ph))
    return srt, ass


def main() -> None:
    OUT.mkdir(exist_ok=True)
    hl, end = headline(), end_card()
    ph = phrases()
    _, ass = write_subs(ph)
    total = sum(b - a for a, b in SEGMENTS)
    cw, ch, cx, cy = CODE_CROP
    parts, labels = [], []
    for i, (a, b) in enumerate(SEGMENTS):
        s, e = a + SRC_OFFSET, b + SRC_OFFSET
        parts.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}];"
                     f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,"
                     f"afade=t=out:st={e - s - 0.06}:d=0.06[a{i}];")
        labels.append(f"[v{i}][a{i}]")
    fc = (
        "".join(parts) + "".join(labels) + f"concat=n={len(SEGMENTS)}:v=1:a=1[cv][ca];"
        f"[cv]tpad=stop_mode=clone:stop_duration={END_HOLD}[s1];"
        f"[s1]crop={cw}:{ch}:{cx}:{cy},scale=1080:{CODE_H}:flags=lanczos[code];"
                f"color=c={NAVY}:s={W}x{H}:r=30:d={total + END_HOLD}[bg];"
        f"[bg][1:v]overlay=0:0[b1];[b1][code]overlay=0:{CODE_Y}:shortest=1[b3];"
        f"[b3]subtitles={ass}[b4];"
        f"[b4][2:v]overlay=0:{CODE_Y + CODE_H - 220}:enable='gte(t,{total})'[vout];"
        f"[ca]apad=pad_dur={END_HOLD},afade=t=out:st={total}:d={END_HOLD},"
        "loudnorm=I=-15:TP=-1.5:LRA=11[aout]"
    )
    out = OUT / "lazy_short.mp4"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-loop", "1", "-i", str(hl), "-loop", "1", "-i", str(end),
        "-filter_complex", fc, "-map", "[vout]", "-map", "[aout]", "-t", f"{total + END_HOLD:.2f}",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out),
    ], check=True)
    print(out, f"{total + END_HOLD:.1f}s", len(ph), "captions")


if __name__ == "__main__":
    main()
