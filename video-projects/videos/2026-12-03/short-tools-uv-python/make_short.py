"""Python, decoded · Tools #2: Python 3.15 next to 3.12 with uv.

uv run --python 3.12 --with pillow --with numpy --with cairosvg python make_short.py               -> out/tools_uv_python.mp4
uv run --python 3.12 --with pillow --with numpy --with cairosvg python make_short.py --still 0 2 9 -> out/_still_<t>.png

Numbers: runs/speed-20261203-2129.jsonl (5 pairs x 3 rounds, bench.py x20; medians 3.12.16 2.928 s, 3.15.2 2.555 s),
runs/install-20261203-2128.jsonl (3 cold installs each). Terminal text: runs/takes/*.txt (real output; the long
SyntaxError path is shortened to …/shop/try315.py). Narration: audio/narration.wav + words.json.
Drawing primitives, captions and sound: copied from Tools #1 (`../short-tools-duckdb/make_short.py`).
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
TOTAL = 55.4
SR = 48000
NAME = "tools_uv_python"

NAVY, PANEL, PANEL2 = (14, 18, 32), (24, 30, 50), (32, 40, 66)
YELLOW, BLUE, WHITE, GREY, DIM = (255, 212, 59), (75, 139, 190), (255, 255, 255), (138, 147, 176), (58, 66, 96)
RED, GREEN, LILAC, ORANGE, TEAL, INK = (255, 95, 95), (91, 214, 138), (239, 215, 250), (246, 166, 56), (0, 90, 80), (12, 12, 16)
DUCK = (255, 240, 0)
FD = "/usr/share/fonts/truetype/dejavu/"
BOLD, SANS, MONO, MONOB, SERIF_I = (FD + "DejaVuSans-Bold.ttf", FD + "DejaVuSans.ttf", FD + "DejaVuSansMono.ttf",
                                    FD + "DejaVuSansMono-Bold.ttf", FD + "DejaVuSerif-BoldItalic.ttf")
FOOT = "5 pairs × 3 rounds · Ryzen 7 7735HS · uv 0.13.10 · CPython 3.12.16 / 3.15.2"
SERIES, EP = "PYTHON, DECODED · TOOLS", "#2"

# ---- real numbers: runs/speed-20261203-2129.jsonl (median of 5 pair medians) and runs/install-20261203-2128.jsonl
P12_RUNS = [2.928, 3.027, 2.918, 2.944, 2.887]
P15_RUNS = [2.538, 2.558, 2.541, 2.555, 2.568]
P12_MED, P15_MED = 2.928, 2.555
TASKS = [("function calls", "fib(25)", 0.163, 0.109), ("objects", "class + __slots__", 0.521, 0.342),
         ("dict counting", "words", 0.521, 0.445), ("sorting", "sorted(strs)", 1.199, 1.140),
         ("float maths", "nbody", 0.508, 0.509)]
INSTALL_15 = [4.70, 4.20, 4.07]
TK = {n: (TAKES / f"{n}.txt").read_text().rstrip("\n").splitlines() for n in ("install", "pinned", "lazy", "trap")}
TK["lazy"] = [l.replace(str(HERE / "demo"), "…") for l in TK["lazy"]]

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
        label = w[0] in ("Next:",)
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
        s0 = max(t0 for t0, _ in SCENES if g[0][1] >= t0 - 1e-6)     # the lead-in never reaches into the previous scene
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
        if ln.lstrip().startswith(("import", "lazy")):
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
T_INSTALL, T_LAZY = W_at("And", 15) - 0.1, W_at("The", 28) - 0.1
T_TRAP, T_NOTE, T_END = W_at("One", 36) - 0.1, W_at("One", 47) - 0.1, W_at("Next", 52)
RACE0, RX0, RX1, RSMAX = 0.15, 300, 1000, 3.2       # race starts at 0.15 s
RSPEED = 1.5                                         # race plays at 1.5x (labelled on screen)


def term_out(d, x, y, lines, t, times, size=29, lh=46, hi=None):
    """Terminal lines; lines[k] appears at times[k]. `hi` maps line index -> (colour, from_t) for a highlight row."""
    hi = hi or {}
    while size > 20 and max(F(MONOB, size).getlength(l) for l in lines) > 1010 - x:
        size -= 1                                   # one size for the whole block, fitted to its longest line
    for k, ln in enumerate(lines):
        if t < times[k]:
            break
        yy = y + k * lh
        if k in hi and t >= hi[k][1]:
            d.rectangle((x - 12, yy - 5, 1018, yy + lh - 6), fill=hi[k][0])
        c = (190, 196, 214)
        if ln.startswith("$"):
            c = YELLOW
        elif "SyntaxError" in ln or ln.startswith("Removed"):
            c = RED
        elif "works on" in ln or "runs on" in ln or ln.startswith(("Installed Python", "Python 3")):
            c = GREEN
        f = F(MONOB if ln.startswith("$") else MONO, size)
        d.text((x, yy), ln, font=f, fill=c)


def race_lane(img, t, y, label, med, col):
    """Bar = share of the script done (fills to the end at its own finish time); timer ticks in real time."""
    d = ImageDraw.Draw(img)
    d.text((80, y - 4), label, font=F(MONOB, 64), fill=col)
    el = clamp((t - RACE0) * RSPEED, 0, med)
    striped_bar(img, RX0, y, RX1 - RX0, 64, el / med, col)
    done = (t - RACE0) * RSPEED >= med
    txt = f"{el:.2f} s"
    f = F(MONOB, 44)
    d.text((RX1 - f.getlength(txt), y + 78), txt, font=f, fill=WHITE if done else GREY)
    if done:
        pill(img, RX0 + 60, y + 100, "done", col, INK, size=30, t=t, t0=RACE0 + med / RSPEED)


def s_hook(img, t):
    header(img, t, 0, "Same script, |two Pythons", emph="two Pythons")
    d = ImageDraw.Draw(img)
    card(img, (40, 420, 1040, 900))
    d.text((80, 440), "bench.py · pure Python", font=F(BOLD, 36), fill=GREY)
    race_lane(img, t, 520, "3.12", P12_MED, BLUE)
    race_lane(img, t, 700, "3.15", P15_MED, YELLOW)
    t13 = RACE0 + P12_MED / RSPEED + 0.15
    d.text((1000 - F(MONO, 26).getlength("playback 1.5×"), 446), "playback 1.5×", font=F(MONO, 26), fill=GREY)
    if t >= t13:
        pill(img, 790, 872, "13% less time", GREEN, INK, size=46, angle=-3, t=t, t0=t13)
        sticker(img, "flame", 520, 876, 90, t, W_at("13%"), "flicker")
    if t >= W_at("every") - 0.1:
        d.text((80, 858), "every pair: 5 of 5", font=F(BOLD, 30), fill=GREEN)
    tf = W_at("Function") - 0.1
    tfl = W_at("Float")
    card(img, (40, 950, 1040, 1420))
    d.text((80, 970), "the 5 tasks in bench.py" if t < tf else "per task, 3.12 → 3.15", font=F(BOLD, 34), fill=GREY)
    for k, (lab, code, a, b) in enumerate(TASKS):
        y = 1030 + k * 76
        focus = (tf <= t < tfl and k == 0) or (t >= tfl and k == 4)
        if focus:
            d.rounded_rectangle((60, y - 8, 1020, y + 62), 14, fill=(48, 58, 92))
        d.text((80, y), lab, font=F(BOLD, 40), fill=WHITE if focus or t < tf else (200, 206, 224))
        d.text((470, y + 8), code, font=F(MONO, 28), fill=GREY)
        if t >= ((tf + 0.1) if k == 0 else (tfl + 0.1) if k == 4 else (W_at("third") + 0.3 + (k - 1) * 0.25)):
            ch = (b - a) / a * 100
            txt = "no change" if abs(ch) < 1 else f"−{abs(ch):.0f}%"
            d.text((1000 - F(MONOB, 42).getlength(txt), y), txt, font=F(MONOB, 42),
                   fill=GREY if abs(ch) < 1 else GREEN)
    foot(img)


def s_install(img, t):
    header(img, t, T_INSTALL, "3.15 in |4 seconds", emph="4 seconds")
    tp = W_at("pinned")
    d = term_card(img, (40, 430, 1040, 760), "~/shop  (my 3.12 project)")
    L = TK["pinned"]
    term_out(d, 80, 510, L, t, [T_INSTALL + 0.3, T_INSTALL + 0.3, W_at("my", 18.5), W_at("my", 18.5) + 0.3],
             size=32, lh=56, hi={1: ((100, 80, 10), tp)})
    if t >= tp:
        pill(img, 820, 560, "pinned", YELLOW, INK, size=40, angle=4, t=t, t0=tp)
    tc = W_at("uv", 23) - 0.1
    t4 = W_at("4 s", 25)
    L = TK["install"]
    if t < tc:
        t4a = W_at("4 s", 16) - 0.1
        if t >= t4a:
            a = ease((t - t4a) / 0.3)
            card(img, (40, 810 + int(40 * (1 - a)), 1040, 1300))
            dd = ImageDraw.Draw(img)
            text_c(dd, 540, 860, "uv python install 3.15", F(MONOB, 44), YELLOW)
            text_c(dd, 540, 950, "4.02 s", F(MONOB, 170), WHITE)
            pill(img, 540, 1215, "download included", YELLOW, INK, size=44, angle=-2, t=t, t0=t4a + 0.3)
    else:
        d = term_card(img, (40, 810, 1040, 1300), "~/shop")
        times = [tc] + [tc + 0.5 + k * (t4 - tc - 0.6) / (len(L) - 2) for k in range(len(L) - 1)]
        term_out(d, 70, 890, L, t, times, size=28, lh=56, hi={len(L) - 2: ((24, 80, 50), t4)})
    if t >= t4:
        pill(img, 540, 1380, "3 cold tries: 4.1–4.7 s", WHITE, INK, size=42, angle=-2, t=t, t0=t4 + 0.2)
    foot(img)


def s_lazy(img, t):
    header(img, t, T_LAZY, "Both, |one folder", emph="one folder")
    d = term_card(img, (40, 430, 1040, 560), "try315.py")
    code_lines(d, 80, 492, ["lazy import json   # new in 3.15"], t, T_LAZY + 0.1, size=34)
    L = TK["lazy"]
    d = term_card(img, (40, 600, 1040, 880), "~/shop")
    term_out(d, 70, 680, L[:3], t, [T_LAZY + 0.2, W_at("runs", 29) - 0.2, W_at("runs", 29)], size=28, lh=56)
    if t >= W_at("runs", 29):
        pill(img, 900, 620, "3.15 ✓", GREEN, INK, size=40, angle=4, t=t, t0=W_at("runs", 29))
    to = W_at("On", 31) - 0.1
    d = term_card(img, (40, 920, 1040, 1300), "~/shop")
    term_out(d, 70, 1000, L[3:], t, [to] + [W_at("syntax") - 0.5 + k * 0.13 for k in range(4)],
             size=28, lh=56)
    if t >= W_at("syntax"):
        pill(img, 900, 940, "3.12 ✗", RED, WHITE, size=40, angle=-4, t=t, t0=W_at("syntax"))
    if t >= W_at("never", 35) - 0.1:
        pill(img, 540, 1380, "project: still 3.12", YELLOW, INK, size=46, angle=-2, t=t, t0=W_at("never", 35) - 0.1)
    foot(img)


def s_trap(img, t):
    header(img, t, T_TRAP, "One |trap", emph="trap")
    L = TK["trap"]
    tu, tin, tdel, treb = W_at("uv", 37) - 0.1, W_at("inside") - 0.1, W_at("deletes"), W_at("rebuilds")
    d = term_card(img, (40, 430, 1040, 830), "~/shop")
    term_out(d, 70, 510, L[:6], t, [tu, tin, tdel - 0.1, treb - 0.1, treb + 0.2, treb + 0.4], size=28, lh=50,
             hi={2: ((110, 30, 30), tdel), 3: ((90, 40, 30), treb)})
    if t >= tdel:
        sticker(img, "broom", 960, 760, 120, t, tdel + 0.1, "sway", out_t=W_at("Add") - 0.2)
    ta = W_at("Add") - 0.1
    if t >= ta:
        d = term_card(img, (40, 880, 1040, 1300), "~/shop  (uv run main.py put 3.12 back)")
        iso = [L[12], L[13], L[14], L[15], L[16]]
        tn = W_at("never", 46)
        term_out(d, 70, 960, iso, t, [ta, ta + 0.6, ta + 0.8, tn - 0.5, tn - 0.3], size=28, lh=56,
                 hi={4: ((24, 80, 50), tn)})
        if t >= W_at("isolated"):
            pill(img, 820, 1285, "--isolated", YELLOW, INK, size=40, angle=-4, t=t, t0=W_at("isolated"), font=MONOB)
        if t >= tn:
            pill(img, 540, 1380, ".venv untouched ✓", GREEN, INK, size=46, angle=-2, t=t, t0=tn)
    dim(img, (40, 430, 1040, 830), ease(prog(t, ta, 0.3)) * 0.6)
    if t >= tdel:
        pill(img, 820, 450, "deletes .venv", RED, WHITE, size=40, angle=4, t=t, t0=tdel)
    foot(img)


def s_note(img, t):
    header(img, t, T_NOTE, "Yours |will differ", emph="will differ")
    d = ImageDraw.Draw(img)
    card(img, (40, 460, 1040, 1100))
    rows = [("1 script · 5 pairs × 3 rounds", T_NOTE + 0.2, WHITE),
            ("my laptop: Ryzen 7 7735HS", T_NOTE + 0.8, WHITE),
            ("uv's builds: 3.12.16 vs 3.15.2", T_NOTE + 1.4, GREY),
            ("install: 3 cold tries, 4.1–4.7 s", T_NOTE + 2.0, GREY),
            ("defaults: JIT off, GIL on", T_NOTE + 2.6, GREY)]
    for k, (txt, t0, col) in enumerate(rows):
        if t >= t0:
            a = ease((t - t0) / 0.25)
            d.text((90 + 30 * (1 - a), 500 + k * 115), txt, font=F(BOLD, 50 if k < 2 else 42), fill=col)
    foot(img)


def s_end(img, t):
    header(img, t, T_END, "Next: |Tools #3", emph="Tools #3")
    d = ImageDraw.Draw(img)
    card(img, (80, 520, 1000, 1180))
    text_c(d, 540, 640, "Polars", F(MONOB, 96), WHITE)
    text_c(d, 540, 770, "vs pandas", F(BOLD, 70), GREY)
    text_c(d, 540, 900, "same CSV", F(SERIF_I, 90), YELLOW)
    pill(img, 540, 1330, "Follow for Tools #3", YELLOW, INK, size=54, angle=-4, t=t, t0=T_END + 0.2)


SCENES = [(0, s_hook), (T_INSTALL, s_install), (T_LAZY, s_lazy), (T_TRAP, s_trap), (T_NOTE, s_note), (T_END, s_end)]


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
    ev += [(RACE0, "sweep"), (RACE0 + P15_MED / RSPEED, "pop"), (RACE0 + P12_MED / RSPEED, "pop"), (RACE0 + P12_MED / RSPEED + 0.15, "ding"), (W_at("13%"), "pop"),
           (W_at("Function") - 0.1, "pop"), (W_at("Float") + 0.1, "pop"),
           (W_at("pinned"), "pop"), (W_at("4 s", 16) - 0.1, "pop"), (W_at("4 s", 25), "ding"),
           (W_at("runs", 29), "pop"), (W_at("syntax"), "buzz"), (W_at("never", 35) - 0.1, "pop"),
           (W_at("deletes"), "impact"), (W_at("isolated"), "pop"), (W_at("never", 46), "ding"),
           (W_at("laptop"), "pop"), (TOTAL - 0.45, "whoosh")]
    tc = W_at("uv", 23) - 0.1
    ev += [(tc + i * 0.09, "click") for i in range(4)]
    ev += [(W_at("uv", 37) - 0.1 + i * 0.09, "click") for i in range(4)]
    ev += [(W_at("Add") - 0.1 + i * 0.09, "click") for i in range(4)]
    ev += [(T_LAZY + 0.1 + i * 0.09, "click") for i in range(4)]
    ev += [(W_at("On", 31) - 0.1 + i * 0.09, "click") for i in range(4)]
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
