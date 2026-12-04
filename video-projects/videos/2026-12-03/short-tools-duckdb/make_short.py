"""Python, decoded · Tools #1: pandas vs DuckDB on a 1 GB CSV.

uv run --with pillow --with numpy --with cairosvg python make_short.py                -> out/tools_duckdb.mp4 (+ .en.srt)
uv run --with pillow --with numpy --with cairosvg python make_short.py --still 0 2 9  -> out/_still_<t>.png

Numbers (v5): the quiet-machine race `runs/race-20261203-221149.jsonl` (10 rounds each: pandas 0.92-0.96 s / 3.12 GB,
DuckDB 0.51-0.55 s / 0.70-0.86 GB, usecols 1.81-1.83 s / 0.95 GB, pyarrow 1.67-3.17 s / 3.34-3.66 GB); the busy
afternoon races (-1740, -1901) shown as "first runs, ~10x slower". Terminal text: `runs/takes/` (real output; time line = median
run, see runs/takes/README.md). Narration: audio/narration.wav + words.json. Music: CC60 #1's bed. SFX synthesized.
Drawing primitives and sound: copied from CC60 #2 (`../short-cc60-context/make_short.py`).
"""
from __future__ import annotations

import io
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT, AUD, TAKES = HERE / "out", HERE / "audio", HERE / "runs/takes"
STICKERS = HERE.parents[3] / "video-editor/packages/core/src/video_editor_core/icons/sticker"
MUSIC = HERE.parent.parent / "2026-11-30/short-cc60-claude-md/audio/v2/music_bed.mp3"
WORDS = json.loads((AUD / "words.json").read_text())
FPS, W, H = 30, 1080, 1920
TOTAL = 58.6
SR = 48000
NAME = "tools_duckdb"

NAVY, PANEL, PANEL2 = (14, 18, 32), (24, 30, 50), (32, 40, 66)
YELLOW, BLUE, WHITE, GREY, DIM = (255, 212, 59), (75, 139, 190), (255, 255, 255), (138, 147, 176), (58, 66, 96)
RED, GREEN, LILAC, ORANGE, TEAL, INK = (255, 95, 95), (91, 214, 138), (239, 215, 250), (246, 166, 56), (0, 90, 80), (12, 12, 16)
DUCK = (255, 240, 0)
FD = "/usr/share/fonts/truetype/dejavu/"
BOLD, SANS, MONO, MONOB, SERIF_I = (FD + "DejaVuSans-Bold.ttf", FD + "DejaVuSans.ttf", FD + "DejaVuSansMono.ttf",
                                    FD + "DejaVuSansMono-Bold.ttf", FD + "DejaVuSerif-BoldItalic.ttf")
FOOT = "10 runs each, quiet laptop · Ryzen 7 7735HS · pandas 3.1 · duckdb 2.0"
SERIES, EP = "PYTHON, DECODED · TOOLS", "#1"

# ---- real numbers: quiet race runs/race-20261203-221149.jsonl (10 rounds per engine)
PD_RUNS = [0.92, 0.95, 0.95, 0.96, 0.94, 0.94, 0.93, 0.92, 0.94, 0.96]
DK_RUNS = [0.54, 0.55, 0.53, 0.53, 0.51, 0.53, 0.54, 0.54, 0.53, 0.51]
UC_RUNS = [1.81, 1.81, 1.82, 1.82, 1.83, 1.83, 1.82, 1.81, 1.82, 1.82]
PA_RUNS = [2.82, 3.02, 3.17, 2.71, 2.86, 2.33, 1.85, 1.79, 1.74, 1.67]
PD_GB, DK_GB_LO, DK_GB_HI, UC_GB, PA_GB = 3.12, 0.70, 0.86, 0.95, "3.34–3.66 GB"   # decimal GB = MiB * 1024**2 / 1e9
# the busy afternoon races (race-20261203-1740 + -1901): same code, same file, ~10x slower; RAM identical for pandas
PD_BUSY = [14.80, 15.39, 13.72, 14.52, 13.45, 12.57, 8.62, 9.03, 8.96, 8.85]
DK_BUSY = [5.14, 4.84, 5.35, 5.07, 5.04, 5.44, 5.68, 5.29, 5.46, 5.43]
ROWS, CSV_GB = 17_000_000, 1.00
PD_OUT = (TAKES / "pandas_top10.txt").read_text().rstrip("\n").splitlines()[:-1]   # result lines only
DK_OUT = (TAKES / "duckdb_top10.txt").read_text().rstrip("\n").splitlines()[:-1]
CSV_HEAD = ["order_id,order_ts,city,category,payment,qty,amount",
            "0,2025-09-30 17:30:29,Jaipur,electronics,wallet,3,2015.0",
            "1,2025-09-03 20:56:59,Pune,books,UPI,4,2325.45"]

_fonts: dict = {}


def F(p: str, s: int) -> ImageFont.FreeTypeFont:
    if (p, s) not in _fonts:
        _fonts[(p, s)] = ImageFont.truetype(p, s)
    return _fonts[(p, s)]


def W_at(word: str, after: float = 0.0) -> float:
    for w, s, _ in WORDS:
        if s >= after - 0.01 and w.strip(",.?:").lower() == word.lower():
            return s
    raise KeyError(word)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def back(x):
    x = clamp(x)
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def prog(t, t0, d):
    return clamp((t - t0) / d)


# ------------------------------------------------------------------ drawing primitives
def background() -> Image.Image:
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    for y in range(20, H, 44):
        for x in range(20, W, 44):
            d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(28, 34, 56))
    return img


BG = background()


def sticker_img(name: str, size: int) -> Image.Image:
    key = (name, size)
    if key not in _fonts:
        png = cairosvg.svg2png(url=str(STICKERS / f"{name}.svg"), output_width=size, output_height=size)
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        # house drop shadow: a dark offset copy of the silhouette
        a = im.split()[3].point(lambda v: int(v * 0.45))
        base = Image.new("RGBA", (size + 12, size + 12), (0, 0, 0, 0))
        black = Image.new("RGBA", im.size, (0, 0, 0, 0))
        black.putalpha(a)
        base.alpha_composite(black, (8, 10))
        base.alpha_composite(im, (0, 0))
        _fonts[key] = base
    return _fonts[key]


def sticker(img: Image.Image, name: str, cx: float, cy: float, size: int, t: float, t0: float,
            idle: str = "", out_t: float | None = None) -> None:
    """Pop entrance (overshoot), keyline-first reveal, small idle loop, optional exit."""
    if t < t0:
        return
    p = (t - t0) / 0.38
    sc = back(p) if p < 1 else 1.0
    if out_t is not None and t > out_t:
        sc *= 1 - ease((t - out_t) / 0.25)
    if sc <= 0.02:
        return
    ang = 0.0
    sy = 1.0
    if idle == "sway":
        ang = 8 * math.sin((t - t0) * 5)
    elif idle == "bob":
        cy += 6 * math.sin((t - t0) * 4)
    elif idle == "flicker":
        sy = 1 + 0.05 * math.sin((t - t0) * 23) + 0.03 * math.sin((t - t0) * 37)
    elif idle == "wobble":
        ang = 4 * math.sin((t - t0) * 3)
    im = sticker_img(name, size)
    w = max(2, int(im.width * sc))
    h = max(2, int(im.height * sc * sy))
    im = im.resize((w, h), Image.BICUBIC)
    if ang:
        im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    if p < 0.5:  # keyline first: the white silhouette shows before the colour fills
        k = Image.new("RGBA", im.size, (255, 255, 255, 0))
        k.putalpha(im.split()[3])
        im = Image.blend(k, im, clamp(p * 2))
    img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def pill(img: Image.Image, cx: float, cy: float, text: str, fill, fg=INK, size: int = 50, angle: float = 0,
         t: float = 1e9, t0: float = -1, font: str = BOLD, strike: bool = False) -> None:
    """Neubrutalist pill: black outline, hard black offset shadow, slight tilt, pop entrance."""
    if t < t0:
        return
    sc = back((t - t0) / 0.32)
    f = F(font, size)
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + size * 1.1, th + size * 0.75
    im = Image.new("RGBA", (int(pw + 20), int(ph + 20)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = ph / 2
    d.rounded_rectangle((9, 9, pw + 9, ph + 9), r, fill=(0, 0, 0, 255))
    d.rounded_rectangle((1, 1, pw, ph), r, fill=fill, outline=(0, 0, 0, 255), width=4)
    tx, ty = (pw - tw) / 2 - bb[0], (ph - th) / 2 - bb[1]
    d.text((tx, ty), text, font=f, fill=fg)
    if strike:
        sp = ease((t - t0 - 0.25) / 0.3)
        if sp > 0:
            d.line((tx - 6, ph / 2, tx - 6 + (tw + 12) * sp, ph / 2), fill=RED, width=7)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if sc != 1:
        im = im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.BICUBIC)
    img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def striped_bar(img: Image.Image, x: int, y: int, w: int, h: int, frac: float, c1, c2=(255, 255, 255)) -> None:
    """Context-window bar: dark track with black outline, diagonal-striped fill to `frac`."""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x + 8, y + 8, x + w + 8, y + h + 8), 16, fill=(0, 0, 0))
    d.rounded_rectangle((x, y, x + w, y + h), 16, fill=(10, 40, 46), outline=(0, 0, 0), width=4)
    fw = int((w - 8) * clamp(frac))
    if fw < 4:
        return
    st = Image.new("RGBA", (fw, h - 8), c1 + (255,))
    sd = ImageDraw.Draw(st)
    for k in range(-h, fw + h, 34):
        sd.polygon([(k, h), (k + 16, h), (k + 16 + h, 0), (k + h, 0)], fill=tuple(int(a * 0.82 + b * 0.18)
                                                                                  for a, b in zip(c1, c2)) + (255,))
    m = Image.new("L", st.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, fw - 1, h - 9), 12, fill=255)
    img.paste(st, (x + 4, y + 4), m)


def card(img: Image.Image, box, fill=PANEL, alpha: float = 1.0, radius: int = 28) -> None:
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0 + 10, y0 + 10, x1 + 10, y1 + 10), radius, fill=(0, 0, 0))
    d.rounded_rectangle(box, radius, fill=fill, outline=(0, 0, 0), width=4)


def dim(img: Image.Image, box, amount: float) -> None:
    if amount <= 0:
        return
    x0, y0, x1, y1 = [int(v) for v in box]
    region = img.crop((x0, y0, x1 + 12, y1 + 12))
    region = Image.blend(region, Image.new(region.mode, region.size, NAVY + ((255,) if region.mode == "RGBA" else ())),
                         0.6 * amount)
    img.paste(region, (x0, y0))


def text_c(d: ImageDraw.ImageDraw, cx, y, s, font, fill):
    bb = font.getbbox(s)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y), s, font=font, fill=fill)


def header(img: Image.Image, t: float, t0: float, line1: str, line2: str = "", t2: float | None = None,
           emph: str = "") -> None:
    d = ImageDraw.Draw(img)
    d.text((48, 64), SERIES, font=F(MONOB, 30), fill=GREY)
    d.text((48 + F(MONOB, 30).getlength(SERIES + " "), 64), EP, font=F(MONOB, 30), fill=YELLOW)
    a = ease((t - t0) / 0.25) if t0 > 0 else 1.0
    y = 140 + 30 * (1 - a)
    parts = line1.split("|")  # "|"-separated runs; the one equal to emph is drawn as yellow serif italic
    sz = 82
    while sz > 40:
        widths = [F(SERIF_I if p == emph else BOLD, sz + (6 if p == emph else 0)).getlength(p) for p in parts]
        if sum(widths) <= W - 96:
            break
        sz -= 2
    x = 48
    for part in parts:
        ff = F(SERIF_I, sz + 6) if part == emph else F(BOLD, sz)
        d.text((x, y + (82 - sz) / 2), part, font=ff, fill=YELLOW if part == emph else WHITE)
        x += ff.getlength(part)
    if line2 and t2 is not None and t >= t2:
        b = ease((t - t2) / 0.25)
        d.text((48, 248 + 20 * (1 - b)), line2, font=F(BOLD, 74), fill=YELLOW)


def foot(img: Image.Image) -> None:
    ImageDraw.Draw(img).text((48, 1452), FOOT, font=F(SANS, 26), fill=GREY)




# ------------------------------------------------------------------ captions (active-word pill)
def phrases() -> list[list]:
    toks = []
    for w, s0, e in WORDS:
        a, _, b = w.partition(" ")
        if b and not a[0].isdigit():          # "Ten runs" -> two words; "3 GB", "17 million" stay together
            m = (s0 + e) / 2
            toks += [[a, s0, m], [b, m, e]]
        else:
            toks.append([w, s0, e])
    out, g = [], []
    for i, w in enumerate(toks):
        g.append(w)
        weak = w[0].lower() in ("a", "the", "to", "for", "i", "in", "your", "of", "on", "and", "my", "from", "next")
        label = w[0] in ("Top:", "Bottom:", "Next:")
        end = w[0].endswith((".", ",", ":", "?"))
        nxt_ends = i + 1 < len(toks) and toks[i + 1][0].endswith((".", ",", "?")) and len(g) < 6
        cut = (len(g) >= 4 and not weak) or len(g) == 6 or end
        if i == len(toks) - 1 or (cut and not label and (not nxt_ends or w[0].endswith("."))):
            out.append(g); g = []
    k = 0
    while k < len(out):                       # never a lone-word cue: join it to the next phrase
        if len(out[k]) == 1 and k + 1 < len(out):
            out[k + 1] = out[k] + out[k + 1]; del out[k]
        else:
            k += 1
    return out


PHRASES = phrases()


def captions(img: Image.Image, t: float) -> None:
    cur = None
    for i, g in enumerate(PHRASES):
        nxt = PHRASES[i + 1][0][1] if i + 1 < len(PHRASES) else g[-1][2] + 0.6
        end = min(nxt, g[-1][2] + 0.25)
        cut = next((t0 for t0, _ in SCENES if g[0][1] < t0 <= end), None)
        s0 = max(t0 for t0, _ in SCENES if g[0][1] >= t0 - 1e-6)
        if max(g[0][1] - 0.05, s0) <= t < (cut if cut is not None else end):
            cur = g
    if not cur:
        return
    d = ImageDraw.Draw(img)
    sz = 72
    while True:
        f = F(BOLD, sz)
        words = [w[0] for w in cur]
        widths = [max(f.getlength(w), sz * 0.55) for w in words]
        gap = 30
        total = sum(widths) + gap * (len(words) - 1)
        if total <= W - 100 or sz <= 44:
            break
        sz -= 2
    x = (W - total) / 2
    y = 1505
    started = [k for k, (_, s, _) in enumerate(cur) if s - 0.03 <= t]
    act = started[-1] if started and t < cur[started[-1]][2] + 0.25 else -1
    for k, ((w, s, e), wd) in enumerate(zip(cur, widths)):
        if k == act:
            d.rounded_rectangle((x - 14, y - 6, x + wd + 14, y + sz * 1.28), 22, fill=YELLOW)
            d.text((x + (wd - f.getlength(w)) / 2, y), w, font=f, fill=INK)
        else:
            d.text((x + (wd - f.getlength(w)) / 2, y), w, font=f, fill=WHITE, stroke_width=4, stroke_fill=(10, 12, 20))
        x += wd + gap


def wrap(s: str, n: int) -> list[str]:
    out, cur = [], ""
    for w in s.split(" "):
        if len(cur) + len(w) + 1 > n:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        out.append(cur)
    return out or [""]


def term_card(img, box, title):
    x0, y0, x1, y1 = box
    card(img, box, fill=(18, 20, 30))
    d = ImageDraw.Draw(img)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x0 + 26 + i * 34, y0 + 22, x0 + 48 + i * 34, y0 + 44), fill=c)
    d.text((x0 + 140, y0 + 16), title, font=F(MONOB, 28), fill=GREY)
    return d


def code_lines(d, x, y, lines, t, t0, size=29, lh=42, col=WHITE):
    """Type the code in line by line (fast), keyword-ish colouring by line prefix."""
    n = len(lines)
    for k, ln in enumerate(lines):
        p = prog(t, t0 + k * 0.12, 0.25)
        if p <= 0:
            break
        shown = ln[: int(len(ln) * p)]
        c = col
        if ln.lstrip().startswith(("import", "SELECT", "FROM", "GROUP", "LIMIT")):
            c = LILAC
        d.text((x, y + k * lh), shown, font=F(MONO, size), fill=c)


def core_grid(img, x, y, lit: int, colour, t, t0, step=0.045):
    d = ImageDraw.Draw(img)
    for k in range(16):
        cx, cy = x + (k % 8) * 84, y + (k // 8) * 74
        on = k < lit and t >= t0 + k * step
        d.rounded_rectangle((cx, cy, cx + 68, cy + 58), 10, fill=colour if on else (34, 40, 62),
                            outline=(0, 0, 0), width=3)


# ------------------------------------------------------------------ scenes
T_SETUP, T_CODE, T_RESULT = W_at("file") - 0.1, W_at("top", 16.5) - 0.2, W_at("Both") - 0.1
T_MEM, T_FIX, T_NOTE, T_END = W_at("My") - 0.1, W_at("tried") - 0.2, W_at("Ten runs", 49) - 0.1, W_at("next", 53) - 0.1
AX0, AX1, SMAX = 120, 1000, 1.2                   # time axis for the hook dot strips: 0..1.2 s


def ax_x(sec, smax=None):
    return AX0 + (AX1 - AX0) * sec / (smax or SMAX)


def dot_strip(img, t, y, label, col, runs, t0, step=0.07, lab_col=WHITE, show_range=True, smax=None, lab_size=48):
    d = ImageDraw.Draw(img)
    d.text((AX0 - 70, y - 70), label, font=F(BOLD, lab_size), fill=lab_col)
    d.line((AX0, y, AX1, y), fill=(60, 68, 98), width=4)
    shown = 0
    for k, r in enumerate(runs):
        p = (t - t0 - k * step) / 0.25
        if p <= 0:
            continue
        shown += 1
        rad = 16 * back(p)
        x = ax_x(r, smax)
        d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=col, outline=(0, 0, 0), width=3)
    if show_range and shown == len(runs):
        lo, hi = min(runs), max(runs)
        a = ease((t - t0 - len(runs) * step) / 0.3)
        d.line((ax_x(lo, smax), y + 34, ax_x(lo, smax) + (ax_x(hi, smax) - ax_x(lo, smax)) * a, y + 34), fill=col, width=6)
        txt = f"{lo:.2f}–{hi:.2f} s" if hi < 3 else f"{lo:.1f}–{hi:.1f} s"
        f = F(MONOB, 44)
        cx = clamp((ax_x(lo, smax) + ax_x(hi, smax)) / 2, AX0 + f.getlength(txt) / 2, AX1 - f.getlength(txt) / 2)
        d.text((cx - f.getlength(txt) / 2, y + 46), txt, font=f, fill=col)


def axis(img, y, ticks=(0, 0.5, 1.0), smax=None):
    d = ImageDraw.Draw(img)
    for sec in ticks:
        x = ax_x(sec, smax)
        lab = f"{sec:g} s"
        d.line((x, y - 8, x, y + 8), fill=GREY, width=3)
        d.text((x - F(MONO, 28).getlength(lab) / 2, y + 14), lab, font=F(MONO, 28), fill=GREY)


def ram_row(img, y, label, gb, col, t, t0, txt=None):
    if t < t0:
        return
    d = ImageDraw.Draw(img)
    g = ease((t - t0) / 0.4)
    d.text((80, y), label, font=F(BOLD, 40), fill=WHITE)
    striped_bar(img, 300, y - 6, 700, 60, g * gb / 3.4, col)
    tx = txt or f"{gb:.2f} GB"
    d.text((1000 - F(MONOB, 38).getlength(tx), y + 62), tx, font=F(MONOB, 38), fill=col)


def s_hook(img, t):
    header(img, t, 0, "1 GB CSV, |10 runs", emph="10 runs")
    card(img, (40, 430, 1040, 930))
    dot_strip(img, t, 560, "DuckDB", GREEN, DK_RUNS, 0.10, lab_col=DUCK)
    dot_strip(img, t, 770, "pandas", RED, PD_RUNS, 0.30)
    axis(img, 880)
    card(img, (40, 970, 1040, 1310))
    ImageDraw.Draw(img).text((80, 990), "RAM", font=F(BOLD, 40), fill=GREY)
    ram_row(img, 1060, "DuckDB", DK_GB_HI, GREEN, t, 1.4, f"{DK_GB_LO:.2f}–{DK_GB_HI:.2f} GB")
    ram_row(img, 1190, "pandas", PD_GB, RED, t, 1.6)
    pill(img, 800, 1000, "~¼ the RAM", GREEN, INK, size=50, angle=4, t=t, t0=2.2)
    if t >= W_at("same"):
        pill(img, 540, 1385, "SAME ANSWER ✓", WHITE, INK, size=52, angle=-2, t=t, t0=W_at("same"))
    foot(img)


def s_setup(img, t):
    header(img, t, T_SETUP, "The |test", emph="test")
    d = ImageDraw.Draw(img)
    card(img, (40, 440, 1040, 880))
    d.text((80, 470), "orders.csv", font=F(MONOB, 60), fill=WHITE)
    if t >= W_at("17 million") - 0.3:
        pill(img, 760, 500, f"{CSV_GB:.2f} GB", YELLOW, INK, size=46, angle=4, t=t, t0=W_at("17 million") - 0.3)
        d.text((80, 560), f"{ROWS:,} rows", font=F(MONOB, 56), fill=YELLOW)
    for k, ln in enumerate(CSV_HEAD):
        d.text((80, 660 + k * 52), ln[:48] + ("…" if len(ln) > 48 else ""), font=F(MONO, 30),
               fill=LILAC if k == 0 else (190, 196, 214))
    if t >= W_at("question"):
        yo = int(960 + 50 * (1 - ease((t - W_at("question")) / 0.3)))
        card(img, (40, yo, 1040, yo + 330), fill=PANEL2)
        d.text((80, yo + 30), "THE QUESTION", font=F(BOLD, 40), fill=GREY)
        if t >= W_at("revenue"):
            d.text((80, yo + 100), "revenue per city", font=F(BOLD, 64), fill=WHITE)
        if t >= W_at("10", 15):
            d.text((80, yo + 190), "→ top 10", font=F(SERIF_I, 70), fill=YELLOW)
        sticker(img, "indian-rupee", 900, yo + 190, 150, t, W_at("revenue"), "bob")
    foot(img)


PD_CODE = ['df = pd.read_csv("orders.csv")',
           'top = (df.groupby("city")["amount"]',
           '         .agg(revenue="sum", orders="count")',
           '         .sort_values("revenue", ascending=False)',
           '         .head(10))']
DK_CODE = ['top = duckdb.sql("""',
           '  SELECT city, round(sum(amount), 2) AS revenue,',
           '         count(*) AS orders',
           "  FROM 'orders.csv'",
           '  GROUP BY city ORDER BY revenue DESC',
           '  LIMIT 10""")']


def s_code(img, t):
    header(img, t, T_CODE, "Same question, |two tools", emph="two tools")
    top, bot = (40, 440, 1040, 840), (40, 890, 1040, 1300)
    d = term_card(img, top, "pandas_top10.py")
    code_lines(d, 70, 520, PD_CODE, t, W_at("top", 16.5) - 0.1, size=27, lh=56)
    d = term_card(img, bot, "duckdb_top10.py")
    code_lines(d, 70, 970, DK_CODE, t, W_at("bottom") - 0.1, size=27, lh=56)
    t_read = W_at("whole")
    if t >= t_read:
        pill(img, 800, 820, "loads the whole file", ORANGE, INK, size=38, angle=-3, t=t, t0=t_read)
    if t >= W_at("query"):
        pill(img, 860, 905, "1 SQL query", DUCK, INK, size=42, angle=-4, t=t, t0=W_at("query"))
    if t >= W_at("database"):
        pill(img, 290, 1365, "no database server", WHITE, INK, size=42, angle=3, t=t, t0=W_at("database"))
    if t >= W_at("install"):
        pill(img, 780, 1375, "uv add duckdb", GREEN, INK, size=42, angle=-3, t=t, t0=W_at("install"), font=MONOB)
    b = W_at("bottom")
    dim(img, bot, 1 - ease(prog(t, b - 0.2, 0.3)))
    dim(img, top, ease(prog(t, b - 0.2, 0.3)) * (1 - ease(prog(t, W_at("database") - 0.3, 0.3))))
    foot(img)


def s_result(img, t):
    header(img, t, T_RESULT, "Same |top 10", emph="top 10")
    top, bot = (40, 440, 1040, 830), (40, 880, 1040, 1290)
    d = term_card(img, top, "$ python pandas_top10.py")
    for k, ln in enumerate(PD_OUT):
        hi = ln.startswith("Lucknow") and t >= W_at("paisa") - 0.2
        if hi:
            d.rectangle((60, 520 + k * 46 - 4, 1020, 520 + k * 46 + 40), fill=(120, 96, 10))
        d.text((70, 520 + k * 46), ln, font=F(MONO, 31), fill=YELLOW if ln.startswith("time") else WHITE)
    d = term_card(img, bot, "$ python duckdb_top10.py")
    body = DK_OUT[0][1:-1].replace("), (", "),|(").split("|")
    lines = ["[" + body[0]] + [" " + b for b in body[1:-1]] + [" " + body[-1] + "]"] + DK_OUT[1:]
    for k, ln in enumerate(lines):
        hi = "Lucknow" in ln and t >= W_at("paisa") - 0.2
        if hi:
            d.rectangle((60, 960 + k * 50 - 4, 1020, 960 + k * 50 + 42), fill=(120, 96, 10))
        d.text((70, 960 + k * 50), ln, font=F(MONO, 30), fill=YELLOW if ln.startswith("time") else WHITE)
    if t >= W_at("same", 28):
        pill(img, 820, 470, "✓ same top 10", GREEN, INK, size=40, angle=4, t=t, t0=W_at("same", 28))
    if t >= W_at("paisa"):
        pill(img, 540, 1380, "₹2,139,296,206.51 both", YELLOW, INK, size=44, angle=-2, t=t, t0=W_at("paisa"))
    foot(img)


def s_mem(img, t):
    header(img, t, T_MEM, "Busy vs |quiet", emph="quiet")
    d = ImageDraw.Draw(img)
    card(img, (40, 430, 1040, 1000))
    d.text((80, 450), "Same code, same file: time", font=F(BOLD, 40), fill=GREY)
    tf = W_at("first") - 0.1
    sm = 16.0
    dot_strip(img, t, 600, "pandas · first runs (busy)", RED, PD_BUSY, tf, step=0.04, smax=sm, lab_size=36)
    dot_strip(img, t, 760, "pandas · quiet", RED, PD_RUNS, tf + 0.6, step=0.03, smax=sm, lab_size=36, show_range=False)
    tb = W_at("both", T_MEM) - 0.2
    dot_strip(img, t, 900, "DuckDB · busy / quiet", GREEN, DK_BUSY + DK_RUNS, tb, step=0.02, smax=sm,
              lab_size=36, lab_col=DUCK, show_range=False)
    if t >= tb + 0.5:
        f = F(MONOB, 32)
        d.text((ax_x(0.53, sm) + 26, 906), "0.51–0.55", font=f, fill=GREEN)
        d.text((ax_x(5.68, sm) + 26, 906), "4.8–5.7 s", font=f, fill=GREEN)
    axis(img, 950, ticks=(0, 5, 10, 15), smax=sm)
    if t >= tf + 0.9:
        d.text((ax_x(0.95, sm) + 30, 740), "0.92–0.96 s", font=F(MONOB, 40), fill=RED)
    if t >= W_at("10×"):
        pill(img, 850, 535, "9–16× slower", ORANGE, INK, size=42, angle=4, t=t, t0=W_at("10×"))
    tm = W_at("memory", 35)
    if t >= tm - 0.1:
        yo = int(1040 + 40 * (1 - ease((t - tm + 0.1) / 0.3)))
        card(img, (40, yo, 1040, yo + 270))
        d.text((80, yo + 20), "pandas RAM: never moved", font=F(BOLD, 40), fill=GREY)
        ram_row(img, yo + 100, "pandas", PD_GB, RED, t, W_at("held") - 0.1, f"{PD_GB:.2f} GB · all 20 runs")
    dim(img, (40, 430, 1040, 1000), ease(prog(t, tm, 0.3)) * 0.5)
    foot(img)


def s_fix(img, t):
    header(img, t, T_FIX, "The pandas |fixes", emph="fixes")
    d = ImageDraw.Draw(img)
    card(img, (40, 440, 1040, 1300))
    rows = [("default", 'pd.read_csv(f)', PD_RUNS, WHITE, T_FIX + 0.3, f"{PD_GB:.2f} GB"),
            ("2 columns", 'usecols=["city","amount"]', UC_RUNS, ORANGE, W_at("only") - 0.1, f"{UC_GB:.2f} GB"),
            ("pyarrow", 'engine="pyarrow"', PA_RUNS, ORANGE, W_at("pyarrow") - 0.1, PA_GB)]
    for k, (lab, code, runs, col, t0, gb) in enumerate(rows):
        if t < t0:
            continue
        y = 480 + k * 270
        a = ease((t - t0) / 0.3)
        d.text((80 + 30 * (1 - a), y), lab, font=F(BOLD, 46), fill=col)
        d.text((80 + 30 * (1 - a), y + 60), code, font=F(MONO, 30), fill=(190, 196, 214))
        lo, hi = min(runs), max(runs)
        striped_bar(img, 80, y + 115, 920, 54, a * hi / 3.4, RED if k == 0 else ORANGE)
        rt = f"{lo:.2f}–{hi:.2f} s · {gb}"
        d.text((1000 - F(MONOB, 34).getlength(rt), y + 8), rt, font=F(MONOB, 34), fill=WHITE)
    ImageDraw.Draw(img).text((60, 1330), "each fix tested alone", font=F(BOLD, 30), fill=GREY)
    if t >= W_at("slow"):
        pill(img, 760, 975, "⅓ RAM, ~2× slower", RED, WHITE, size=42, angle=-4, t=t, t0=W_at("slow"))
    if t >= W_at("slower", 48):
        pill(img, 820, 1245, "slower", RED, WHITE, size=42, angle=4, t=t, t0=W_at("slower", 48))
    foot(img)


def s_note(img, t):
    header(img, t, T_NOTE, "Yours |will differ", emph="will differ")
    d = ImageDraw.Draw(img)
    card(img, (40, 460, 1040, 1180))
    rows = [("10 runs each, quiet laptop", T_NOTE + 0.2, WHITE),
            ("my laptop: Ryzen 7 7735HS", T_NOTE + 0.5, WHITE),
            ("first runs (busy): ~10× slower", T_NOTE + 0.8, GREY),
            ("file in page cache", T_NOTE + 1.1, GREY),
            ("import time not counted", T_NOTE + 1.4, GREY)]
    for k, (txt, t0, col) in enumerate(rows):
        if t >= t0:
            a = ease((t - t0) / 0.25)
            d.text((90 + 30 * (1 - a), 500 + k * 120), txt, font=F(BOLD, 50 if k < 2 else 42), fill=col)
    foot(img)


def s_end(img, t):
    header(img, t, T_END, "Next: |Tools #2", emph="Tools #2")
    d = ImageDraw.Draw(img)
    card(img, (80, 520, 1000, 1180))
    text_c(d, 540, 640, "Python 3.15", F(MONOB, 86), WHITE)
    text_c(d, 540, 760, "next to 3.12", F(BOLD, 70), GREY)
    text_c(d, 540, 900, "with uv", F(SERIF_I, 90), YELLOW)
    pill(img, 540, 1330, "Follow for Tools #2", YELLOW, INK, size=54, angle=-4, t=t, t0=T_END + 0.2)


SCENES = [(0, s_hook), (T_SETUP, s_setup), (T_CODE, s_code), (T_RESULT, s_result), (T_MEM, s_mem),
          (T_FIX, s_fix), (T_NOTE, s_note), (T_END, s_end)]


def frame(t: float) -> Image.Image:
    img = BG.copy().convert("RGBA")
    i = max(k for k, (t0, _) in enumerate(SCENES) if t >= t0)
    t0, fn = SCENES[i]
    fn(img, t)
    if i > 0 and t - t0 < 0.18:
        p = ease((t - t0) / 0.18)
        sh = int(140 * (1 - p))
        img = Image.alpha_composite(BG.copy().convert("RGBA"), img.transform(img.size, Image.AFFINE, (1, 0, -sh, 0, 1, 0)))
    captions(img, t)
    if t > TOTAL - 0.25:
        img = Image.blend(img, FIRST, ease((t - (TOTAL - 0.25)) / 0.25))
    return img


def render(stills: list[float] | None = None) -> None:
    global FIRST
    FIRST = BG.copy().convert("RGBA")
    s_hook(FIRST, 0.0)
    if stills:
        for s in stills:
            frame(s).convert("RGB").save(OUT / f"_still_{s:05.2f}.png")
        return
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                          "-pix_fmt", "yuv420p", str(OUT / "_video.mp4")], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
        if k % 150 == 0:
            print(f"frame {k}/{n}", flush=True)
    p.stdin.close()
    p.wait()


FIRST: Image.Image


# ------------------------------------------------------------------ sound
def _env(n, a=0.005, r=0.1):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)


def sfx_bank() -> dict:
    rng = np.random.default_rng(7)
    n = int(SR * 0.32); tt = np.linspace(0, 1, n)
    whoosh = 0.35 * np.convolve(rng.standard_normal(n), np.ones(6) / 6, "same") * np.sin(np.pi * tt) ** 2
    n = int(SR * 0.09); t = np.arange(n) / SR
    pop = 0.5 * np.sin(2 * np.pi * (900 - 4000 * t) * t) * _env(n, 0.002, 0.025)
    n = int(SR * 0.9); t = np.arange(n) / SR
    ding = 0.28 * (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1975.5 * t)) * _env(n, 0.003, 0.28)
    n = int(SR * 0.32); t = np.arange(n) / SR
    buzz = 0.16 * (np.sin(2 * np.pi * 110 * t) + 0.3 * np.sin(2 * np.pi * 165 * t)) * _env(n, 0.004, 0.14)
    n = int(SR * 0.018)
    click = 0.18 * rng.standard_normal(n) * _env(n, 0.0005, 0.004)
    n = int(SR * 0.6); t = np.arange(n) / SR
    impact = 0.55 * np.sin(2 * np.pi * (70 * np.exp(-t * 4)) * t * 2) * _env(n, 0.002, 0.18)
    n = int(SR * 0.5); t = np.arange(n) / SR
    sweep = 0.22 * np.convolve(rng.standard_normal(n), np.ones(30) / 30, "same") * np.sin(np.pi * t / 0.5) * 3
    return {"whoosh": whoosh, "pop": pop, "ding": ding, "buzz": buzz, "click": click, "impact": impact, "sweep": sweep}




def sfx_events() -> list[tuple[float, str]]:
    ev = [(t0 - 0.06, "whoosh") for t0, _ in SCENES[1:]]
    ev += [(0.10 + k * 0.07, "pop") for k in range(0, 10, 3)] + [(0.42 + k * 0.08, "pop") for k in (0, 4, 8)]
    ev += [(1.4, "sweep"), (2.2, "ding"), (W_at("same"), "ding"),
           (W_at("17 million") - 0.3, "pop"), (W_at("question"), "pop"), (W_at("revenue"), "pop"),
           (W_at("whole"), "pop"), (W_at("query"), "pop"), (W_at("database"), "pop"), (W_at("install"), "pop"),
           (W_at("same", 28), "pop"), (W_at("paisa"), "ding"),
           (W_at("10×"), "pop"), (W_at("held") - 0.1, "sweep"),
           (W_at("only") - 0.1, "pop"), (W_at("pyarrow") - 0.1, "pop"), (W_at("slow"), "pop"), (W_at("slower", 48), "pop"),
           (W_at("laptop", T_NOTE), "pop"), (T_END + 0.2, "pop"), (TOTAL - 0.45, "whoosh")]
    ev += [(W_at("top", 16.5) - 0.1 + i * 0.09, "click") for i in range(4)]
    ev += [(W_at("bottom") - 0.1 + i * 0.09, "click") for i in range(4)]
    return ev


def write_sfx() -> Path:
    bank = sfx_bank()
    buf = np.zeros(int(SR * (TOTAL + 1)))
    for t, name in sfx_events():
        s = bank[name]
        i = int(t * SR)
        buf[i:i + len(s)] += s[: len(buf) - i]
    st = np.clip(np.stack([buf, buf], 1) * 32767 * 0.6, -32767, 32767).astype(np.int16)
    p = OUT / "_sfx.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    return p


def ts(t: float) -> str:
    h, r = divmod(t, 3600); mm, s = divmod(r, 60)
    return f"{int(h):02d}:{int(mm):02d}:{s:06.3f}".replace(".", ",")


def write_srt() -> None:
    lines = []
    for i, g in enumerate(PHRASES, 1):
        end = min(g[-1][2] + 0.25, PHRASES[i][0][1] if i < len(PHRASES) else TOTAL)
        end = min([end] + [t0 for t0, _ in SCENES if g[0][1] < t0 < end])   # never across a scene cut
        lines.append(f"{i}\n{ts(g[0][1])} --> {ts(end)}\n{' '.join(w[0] for w in g)}\n")
    (OUT / f"{NAME}.en.srt").write_text("\n".join(lines))


def mux(sfx: Path) -> Path:
    out = OUT / f"{NAME}.mp4"
    fc = (f"[2:a]atrim=5:{5 + TOTAL},asetpts=PTS-STARTPTS,volume=-17dB,afade=t=in:d=0.4,"
          f"afade=t=out:st={TOTAL - 1.2}:d=1.2[mus];"
          "[1:a]apad,asplit=2[nar][sc];"
          "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[duck];"
          "[nar][duck][3:a]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-15:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "_video.mp4"), "-i", str(AUD / "narration.wav"),
                    "-i", str(MUSIC), "-i", str(sfx), "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                    "-t", f"{TOTAL:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", str(out)], check=True)
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(out), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    if abs(lufs + 15) > 0.3:  # single-pass loudnorm lands ~1 dB low on speech: correct with plain gain
        tmp = out.with_suffix(".tmp.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:v", "copy", "-af",
                        f"volume={-15 - lufs:.2f}dB,alimiter=limit=0.84:level=false", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", str(tmp)], check=True)
        tmp.replace(out)
    return out


def main() -> None:
    OUT.mkdir(exist_ok=True)
    if "--still" in sys.argv:
        render([float(a) for a in sys.argv[sys.argv.index("--still") + 1:]])
        return
    if "--mux-only" not in sys.argv:
        render()
    write_srt()
    print(mux(write_sfx()))


if __name__ == "__main__":
    main()
