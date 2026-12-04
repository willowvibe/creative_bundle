"""Python, decoded · Tools #3: Polars vs pandas on the same 1 GB CSV.

uv run --python 3.12 --with pillow --with numpy --with cairosvg python make_short.py               -> out/tools_polars.mp4
uv run --python 3.12 --with pillow --with numpy --with cairosvg python make_short.py --still 0 2 9 -> out/_still_<t>.png

Numbers: runs/race-20261203-220748.jsonl (10 rounds, quiet laptop): pandas 0.93-0.98 s / 3.12 GB, Polars read_csv
0.49-0.54 s / 3.05 GB, Polars scan_csv 0.25-0.28 s / 1.20 GB. Terminal text: runs/takes/ (real output; display
options in runs/takes/README.md). Narration: audio/. Primitives, captions and sound: from Tools #1.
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
TOTAL = 55.3
SR = 48000
NAME = "tools_polars"

NAVY, PANEL, PANEL2 = (14, 18, 32), (24, 30, 50), (32, 40, 66)
YELLOW, BLUE, WHITE, GREY, DIM = (255, 212, 59), (75, 139, 190), (255, 255, 255), (138, 147, 176), (58, 66, 96)
RED, GREEN, LILAC, ORANGE, TEAL, INK = (255, 95, 95), (91, 214, 138), (239, 215, 250), (246, 166, 56), (0, 90, 80), (12, 12, 16)
DUCK = (255, 240, 0)
FD = "/usr/share/fonts/truetype/dejavu/"
BOLD, SANS, MONO, MONOB, SERIF_I = (FD + "DejaVuSans-Bold.ttf", FD + "DejaVuSans.ttf", FD + "DejaVuSansMono.ttf",
                                    FD + "DejaVuSansMono-Bold.ttf", FD + "DejaVuSerif-BoldItalic.ttf")
FOOT = "10 runs each, quiet laptop · Ryzen 7 7735HS · pandas 3.1 · polars 2.2"
SERIES, EP = "PYTHON, DECODED · TOOLS", "#3"

# ---- real numbers: runs/race-20261203-220748.jsonl, 10 rounds per engine
import json as _j
_R = [_j.loads(l) for l in (HERE / "runs/race-20261203-220748.jsonl").read_text().splitlines()[1:]]
RUNS = {e: [r["seconds"] for r in _R if r["engine"] == e] for e in ("pandas", "polars", "polars_lazy")}
GB = {e: sorted({round(r["peak_rss_mib"] * 1048576 / 1e9, 2) for r in _R if r["engine"] == e}) for e in RUNS}
CORES = {e: sorted(r["avg_cores"] for r in _R if r["engine"] == e)[5] for e in RUNS}
TK = {n: (TAKES / f"{n}.txt").read_text().rstrip("\n").splitlines() for n in
      ("pandas_top10", "polars_top10", "polars_scan_top10", "scan_explain")}
CODE = {n: (HERE / "demo" / f"{n}.py").read_text().rstrip("\n").splitlines() for n in
        ("pandas_top10", "polars_top10", "polars_scan_top10")}
ROWS = 17_000_000
CSV_HEAD = ["order_id,order_ts,city,category,payment,qty,amount",
            "0,2025-09-30 17:30:29,Jaipur,electronics,wallet,3,2015.0"]
POL = (66, 160, 255)      # Polars blue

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
        if ln.lstrip().startswith(("import", "top =", "df =")):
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
T_SETUP, T_CODE, T_LAZY = W_at("17 million") - 0.15, W_at("top", 16.9) - 0.15, W_at("Nothing") - 0.15
T_RESULT, T_MEM, T_NOTE, T_END = W_at("All") - 0.15, W_at("read_csv", 38) - 0.15, W_at("Ten runs") - 0.15, W_at("Next") - 0.05
AX0, AX1, SMAX = 120, 1000, 1.2
ENG = [("pandas", "pandas", RED), ("polars", "Polars read_csv", POL), ("polars_lazy", "Polars scan_csv", GREEN)]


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
    header(img, t, 0, "Same 1 GB CSV, |one word", emph="one word")
    card(img, (40, 420, 1040, 1015))
    for k, (e, lab, col) in enumerate(ENG):
        dot_strip(img, t, 520 + k * 165, lab, col, RUNS[e], 0.10 + k * 0.2, lab_size=42)
    axis(img, 960)
    card(img, (40, 1045, 1040, 1415))
    ImageDraw.Draw(img).text((80, 1060), "peak RAM", font=F(BOLD, 36), fill=GREY)
    d = ImageDraw.Draw(img)
    for k, (e, lab, col) in enumerate(ENG):
        t0 = 1.2 + k * 0.2
        if t < t0:
            continue
        g = GB[e]
        y = 1125 + k * 95
        d.text((80, y), ("pandas", "read_csv", "scan_csv")[k], font=F(BOLD, 38), fill=col)
        striped_bar(img, 310, y - 4, 500, 54, ease((t - t0) / 0.4) * g[-1] / 3.3, col)
        d.text((835, y + 4), f"{g[-1]:.2f} GB", font=F(MONOB, 38), fill=WHITE)
    pill(img, 735, 452, "3.7× faster than pandas", GREEN, INK, size=38, angle=3, t=t, t0=2.1, font=BOLD)
    if t >= W_at("Same", 11.5):
        pill(img, 800, 1067, "SAME ANSWER ✓", WHITE, INK, size=40, angle=-3, t=t, t0=W_at("Same", 11.5))
    foot(img)


def s_setup(img, t):
    header(img, t, T_SETUP, "The |test", emph="test")
    d = ImageDraw.Draw(img)
    card(img, (40, 440, 1040, 820))
    d.text((80, 470), "orders.csv", font=F(MONOB, 60), fill=WHITE)
    pill(img, 800, 500, "1.00 GB", YELLOW, INK, size=46, angle=4, t=t, t0=T_SETUP + 0.2)
    d.text((80, 560), f"{ROWS:,} rows", font=F(MONOB, 56), fill=YELLOW)
    for k, ln in enumerate(CSV_HEAD):
        d.text((80, 670 + k * 52), ln, font=F(MONO, 26),
               fill=LILAC if k == 0 else (190, 196, 214))
    tq = W_at("question") - 0.1
    if t >= tq:
        yo = int(880 + 50 * (1 - ease((t - tq) / 0.3)))
        card(img, (40, yo, 1040, yo + 330), fill=PANEL2)
        d.text((80, yo + 30), "THE QUESTION", font=F(BOLD, 40), fill=GREY)
        if t >= W_at("revenue"):
            d.text((80, yo + 100), "revenue per city", font=F(BOLD, 64), fill=WHITE)
        if t >= W_at("10", 16):
            d.text((80, yo + 190), "→ top 10", font=F(SERIF_I, 70), fill=YELLOW)
        sticker(img, "indian-rupee", 900, yo + 190, 150, t, W_at("revenue"), "bob")
    foot(img)


def s_code(img, t):
    header(img, t, T_CODE, "Three ways, |one question", emph="one question")
    boxes = [(40, 420, 1040, 720), (40, 750, 1040, 1050), (40, 1080, 1040, 1420)]
    names = ["pandas_top10", "polars_top10", "polars_scan_top10"]
    starts = [W_at("top", 16.9) - 0.1, W_at("Middle") - 0.1, W_at("Bottom") - 0.1]
    for k, (box, n, t0) in enumerate(zip(boxes, names, starts)):
        d = term_card(img, box, f"{n}.py")
        code_lines(d, 64, box[1] + 76, [l for l in CODE[n] if l.strip()], t, t0, size=24, lh=44)
        nxt = starts[k + 1] if k < 2 else 1e9
        lit = t0 - 0.2 <= t < nxt or t >= W_at("Nothing") - 1 or (k == 0 and W_at("4", 25.5) - 0.2 <= t < W_at("Bottom") - 0.1)
        dim(img, box, 0.0 if lit else (1.0 if t < t0 else 0.6))
    if t >= W_at("12"):
        pill(img, 860, 760, f"~{CORES['polars']:.0f} cores busy", POL, WHITE, size=38, angle=4, t=t, t0=W_at("12"))
    if t >= W_at("4", 25.5):
        pill(img, 860, 430, f"~{CORES['pandas']:.0f} cores", RED, WHITE, size=38, angle=-4, t=t, t0=W_at("4", 25.5))
    if t >= W_at("scan_csv", 27):
        pill(img, 815, 1100, "one word changed", GREEN, INK, size=38, angle=-3, t=t, t0=W_at("scan_csv", 27))
    foot(img)


def s_lazy(img, t):
    header(img, t, T_LAZY, "Plan |first", emph="first")
    d = term_card(img, (40, 430, 1040, 640), "polars_scan_top10.py")
    code_lines(d, 70, 506, ['top = (pl.scan_csv(...)  # nothing runs yet', '         ... .collect())   # runs here'], t,
               T_LAZY + 0.1, size=28, lh=48)
    tc = W_at("collect")
    if t >= tc:
        pill(img, 810, 660, "lazy until .collect()", YELLOW, INK, size=38, angle=3, t=t, t0=tc)
    tp = W_at("plans") - 0.2
    if t >= tp:
        d = term_card(img, (40, 720, 1040, 1100), "q.explain()  (real plan, excerpt)")
        L = [l for l in TK["scan_explain"] if l.strip().startswith(("AGGREGATE", "[col", "Csv SCAN", "PROJECT"))]
        tw = W_at("two", 33)
        for k, ln in enumerate(L):
            if t < tp + 0.15 + k * 0.12:
                break
            y = 800 + k * 56
            short = ln.strip()
            if "PROJECT" in ln and t >= tw:
                d.rectangle((60, y - 6, 1020, y + 46), fill=(24, 80, 50))
            d.text((70, y), short, font=F(MONOB if "PROJECT" in ln else MONO, 26),
                   fill=GREEN if "PROJECT" in ln else (190, 196, 214))
        if t >= tw:
            pill(img, 700, 1160, "keeps 2 of 7 columns", GREEN, INK, size=44, angle=-2, t=t, t0=tw)
    foot(img)


def s_result(img, t):
    header(img, t, T_RESULT, "Same |top 10", emph="top 10")
    d = term_card(img, (40, 430, 1040, 1240), "$ python polars_scan_top10.py")
    L = TK["polars_scan_top10"]
    tp = W_at("paisa") - 0.2
    for k, ln in enumerate(L):
        y = 510 + k * 47
        if ln.startswith("| Lucknow") and t >= tp:
            d.rectangle((60, y - 4, 1020, y + 40), fill=(120, 96, 10))
        d.text((70, y), ln, font=F(MONO, 31), fill=WHITE)
    for k, (e, lab, col) in enumerate(ENG):
        pill(img, 200 + k * 340, 1300, f"{lab.split()[-1] if k else 'pandas'} ✓", col, INK if k != 1 else WHITE,
             size=36, angle=(-3, 2, -2)[k], t=t, t0=W_at("three", 34) + k * 0.15)
    if t >= W_at("paisa"):
        pill(img, 540, 1395, "₹2,139,296,206.51 all three", YELLOW, INK, size=42, angle=-2, t=t, t0=W_at("paisa"))
    foot(img)


def s_mem(img, t):
    header(img, t, T_MEM, "What |RAM it took", emph="RAM it took")
    d = ImageDraw.Draw(img)
    card(img, (40, 440, 1040, 1150))
    d.text((80, 465), "peak RAM, every run", font=F(BOLD, 42), fill=GREY)
    rows = [("pandas", "read_csv", "pandas", RED, T_MEM + 0.15), ("polars", "read_csv", "Polars", POL, W_at("Polars", 43) - 0.1),
            ("polars_lazy", "scan_csv", "Polars", GREEN, W_at("scan_csv", 44) - 0.1)]
    for k, (e, fn, lib, col, t0) in enumerate(rows):
        if t < t0:
            continue
        y = 560 + k * 190
        g = GB[e]
        d.text((80, y), f"{lib} · {fn}", font=F(BOLD, 44), fill=col)
        striped_bar(img, 80, y + 66, 920, 60, ease((t - t0) / 0.4) * g[-1] / 3.4, col)
        txt = f"{g[0]:.2f}–{g[-1]:.2f} GB" if g[-1] - g[0] >= 0.02 else f"{g[-1]:.2f} GB"
        d.text((1000 - F(MONOB, 40).getlength(txt), y + 4), txt, font=F(MONOB, 40), fill=WHITE)
    if t >= W_at("whole", 39):
        pill(img, 700, 1190, "read_csv: whole file in RAM", ORANGE, INK, size=36, angle=-3, t=t, t0=W_at("whole", 39))
    if t >= W_at("1.2"):
        pill(img, 540, 1330, "scan_csv: 1.2 GB, not 3", GREEN, INK, size=46, angle=2, t=t, t0=W_at("1.2"))
    foot(img)


def s_note(img, t):
    header(img, t, T_NOTE, "Yours |will differ", emph="will differ")
    d = ImageDraw.Draw(img)
    card(img, (40, 460, 1040, 1120))
    rows = [("10 runs each, quiet laptop", T_NOTE + 0.2, WHITE),
            ("Ryzen 7 7735HS, 16 threads", W_at("laptop", 47) - 0.2, WHITE),
            ("file in page cache", W_at("file", 49) - 0.1, GREY),
            ("import time not counted", W_at("memory", 50), GREY),
            ("DuckDB, same file: 0.50 s (Tools #1)", W_at("Yours") - 0.6, GREY)]
    for k, (txt, t0, col) in enumerate(rows):
        if t >= t0:
            a = ease((t - t0) / 0.25)
            d.text((90 + 30 * (1 - a), 500 + k * 115), txt, font=F(BOLD, 46 if k < 2 else 40), fill=col)
    foot(img)


def s_end(img, t):
    header(img, t, T_END, "Next: |Tools #4", emph="Tools #4")
    d = ImageDraw.Draw(img)
    card(img, (80, 520, 1000, 1180))
    text_c(d, 540, 640, "Ruff", F(MONOB, 110), WHITE)
    text_c(d, 540, 790, "vs flake8", F(BOLD, 70), GREY)
    text_c(d, 540, 910, "same repo", F(SERIF_I, 90), YELLOW)
    pill(img, 540, 1330, "Follow for Tools #4", YELLOW, INK, size=54, angle=-4, t=t, t0=T_END + 0.2)


SCENES = [(0, s_hook), (T_SETUP, s_setup), (T_CODE, s_code), (T_LAZY, s_lazy), (T_RESULT, s_result), (T_MEM, s_mem),
          (T_NOTE, s_note), (T_END, s_end)]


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
    ev += [(0.10 + k * 0.2 + 0.05, "pop") for k in range(3)] + [(1.2, "sweep"), (2.1, "ding"), (W_at("Same", 11.5), "ding"),
           (W_at("question"), "pop"), (W_at("revenue"), "pop"), (W_at("12"), "pop"), (W_at("4", 25.5), "pop"),
           (W_at("scan_csv", 27), "pop"), (W_at("collect"), "pop"), (W_at("two", 33), "ding"),
           (W_at("three", 34) + 0.3, "pop"), (W_at("paisa"), "ding"), (T_MEM + 0.15, "sweep"), (W_at("Polars", 43) - 0.1, "sweep"),
           (W_at("scan_csv", 44) - 0.1, "sweep"), (W_at("1.2"), "ding"), (TOTAL - 0.45, "whoosh")]
    for t0 in (W_at("top", 16.9) - 0.1, W_at("Middle") - 0.1, W_at("Bottom") - 0.1):
        ev += [(t0 + i * 0.09, "click") for i in range(4)]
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
