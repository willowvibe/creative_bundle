"""Claude Code in 60s #4: Claude Code headless (`claude -p`) in a bash loop.

uv run --python 3.12 --with pillow --with numpy --with cairosvg python make_short.py               -> out/cc60_headless.mp4
uv run --python 3.12 --with pillow --with numpy --with cairosvg python make_short.py --still 0 2 9 -> out/_still_<t>.png

Numbers: runs/{seq1,par4,seq2}.jsonl + *.summary.json + *.diff (3 Dec, Haiku 5.5, Claude Code 2.1.333). The tile
animations replay the logged per-file times (par4: 4 workers fed in ls order, as xargs -P 4 does); clocks are
scaled to each run's real wall time and the speed-up label is computed from it. Loop on screen = demo/loop.sh
core lines (logging pipe and isolation flags left out, labelled "excerpt"). Renderer base: Tools #2.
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
TOTAL = 54.6
SR = 48000
NAME = "cc60_headless"

NAVY, PANEL, PANEL2 = (14, 18, 32), (24, 30, 50), (32, 40, 66)
YELLOW, BLUE, WHITE, GREY, DIM = (255, 212, 59), (75, 139, 190), (255, 255, 255), (138, 147, 176), (58, 66, 96)
RED, GREEN, LILAC, ORANGE, TEAL, INK = (255, 95, 95), (91, 214, 138), (239, 215, 250), (246, 166, 56), (0, 90, 80), (12, 12, 16)
DUCK = (255, 240, 0)
FD = "/usr/share/fonts/truetype/dejavu/"
BOLD, SANS, MONO, MONOB, SERIF_I = (FD + "DejaVuSans-Bold.ttf", FD + "DejaVuSans.ttf", FD + "DejaVuSansMono.ttf",
                                    FD + "DejaVuSansMono-Bold.ttf", FD + "DejaVuSerif-BoldItalic.ttf")
FOOT = "Claude Code 2.1.333 · Haiku 5.5"
SERIES, EP = "CLAUDE CODE IN 60s", "#4"

# ---- real numbers: runs/*.jsonl and *.summary.json
import json as _j
LOGS = {r: [_j.loads(l) for l in (HERE / f"runs/{r}.jsonl").read_text().splitlines()] for r in ("seq1", "par4", "seq2")}
SUMS = {r: _j.loads((HERE / f"runs/{r}.summary.json").read_text()) for r in LOGS}
COST = {r: sum(x["cost_usd"] for x in LOGS[r]) for r in LOGS}
WALL = {r: SUMS[r]["wall_s"] for r in LOGS}
DIFF = (HERE / "runs/seq1.diff").read_text().splitlines()
LOOP = ['for f in $(ls shop/*.py | grep -v __init__); do',
        '  claude -p "Add a one-line docstring to every ↩',
        '            function in $f. Edit only that file." \\',
        '    --model haiku --allowedTools "Read Edit" \\',
        '    --output-format json',
        'done']                    # ↩ = display wrap only: the prompt is one line in demo/loop.sh


def finish_times(run):
    """Per-file finish times from the logged durations: sequential = running sum, par4 = 4 workers (xargs -P 4)."""
    L = LOGS[run]
    if run != "par4":
        out, acc = [], 0.0
        for x in L:
            acc += x["duration_s"]; out.append(acc)
        return out
    workers = [0.0] * 4
    out = []
    for x in sorted(L, key=lambda x: x["file"]):
        i = workers.index(min(workers)); workers[i] += x["duration_s"]; out.append(workers[i])
    return sorted(out)


FIN = {r: finish_times(r) for r in ("seq1", "par4")}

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
        if ln.lstrip().startswith(("for", "done", "claude")):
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
# beats (owner, 3 Dec): hook -> problem -> explain -> result -> catch -> close
T_PROB, T_LOOP, T_RACE = W_at("My") - 0.12, W_at("claude -p") - 0.12, W_at("One", 28) - 0.12
T_CHECK, T_DIFF, T_NOTE, T_END = W_at("Every", 35.5) - 0.12, W_at("But") - 0.12, W_at("Three", 47.5), W_at("Next") - 0.05
FILES = ['cart', 'coupons', 'dates', 'discount', 'emails', 'invoice', 'loyalty', 'money', 'orders', 'phone', 'pincode', 'ratings', 'refunds', 'report', 'search', 'shipping', 'sizes', 'slug', 'stock', 'tax']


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



def tiles(img, x0, y0, done_at, t, t0, speed, cols=10, size=80, gap=12, col=GREEN):
    """20 file tiles; tile k turns green when the replayed run (t - t0) * speed passes done_at[k]."""
    d = ImageDraw.Draw(img)
    el = max(0.0, (t - t0) * speed)
    n = sum(1 for f in done_at if f <= el)
    for k in range(20):
        x = x0 + (k % cols) * (size + gap); y = y0 + (k // cols) * (size + gap)
        on = k < n
        d.rounded_rectangle((x, y, x + size, y + size), 14, fill=col if on else (40, 46, 70), outline=(0, 0, 0), width=3)
        if on:
            d.text((x + size / 2 - 14, y + size / 2 - 22), "✓", font=F(BOLD, 40), fill=INK)
    return n, min(el, done_at[-1])


def s_hook(img, t):
    header(img, t, 0, "Claude Code, |no chat", emph="no chat")
    d = term_card(img, (40, 430, 1040, 640), "~/shop  bash")
    cmd = '$ claude -p "Add a one-line docstring…"'
    d.text((70, 515), cmd[: int(len(cmd) * clamp((t - 0.1) / 0.6))], font=F(MONOB, 34), fill=YELLOW)
    card(img, (40, 690, 1040, 1100))
    dd = ImageDraw.Draw(img)
    dd.text((80, 710), "in a loop, 4 files at a time", font=F(BOLD, 34), fill=GREY)
    th = W_at("run") - 0.1
    n, el = tiles(img, 80, 780, FIN["par4"], t, th, FIN["par4"][-1] / (W_at("loop", 4) - th))
    dd.text((80, 990), f"{n}/20 files documented", font=F(MONOB, 44), fill=WHITE)
    if t >= W_at("chat") + 0.2:
        pill(img, 820, 1150, "no chat window", WHITE, INK, size=44, angle=-3, t=t, t0=W_at("chat") + 0.2)


def s_problem(img, t):
    header(img, t, T_PROB, "My |problem", emph="problem")
    d = ImageDraw.Draw(img)
    card(img, (40, 430, 1040, 860))
    d.text((80, 450), "shop/  ·  20 files", font=F(MONOB, 38), fill=WHITE)
    tf = W_at("20 files") - 0.1
    for k, name in enumerate(FILES):
        if t < tf + k * 0.03:
            break
        x, y = 80 + (k % 4) * 235, 520 + (k // 4) * 62
        d.rounded_rectangle((x, y, x + 220, y + 50), 10, fill=(34, 40, 62), outline=(0, 0, 0), width=2)
        d.text((x + 12, y + 8), f"{name}.py", font=F(MONO, 26), fill=(200, 206, 224))
    if t >= W_at("36", 6) - 0.1:
        pill(img, 300, 870, "36 functions", YELLOW, INK, size=42, angle=-3, t=t, t0=W_at("36", 6) - 0.1)
    if t >= W_at("not") - 0.05:
        pill(img, 760, 870, "0 docstrings", RED, WHITE, size=42, angle=3, t=t, t0=W_at("not") - 0.05)
    tc = W_at("In", 9.5) - 0.1
    if t >= tc:
        card(img, (40, 960, 1040, 1400))
        d.text((80, 980), "in the chat:", font=F(BOLD, 36), fill=GREY)
        shown = min(20, int((t - tc) / 0.07) + 1)
        for k in range(shown):
            x, y = 80 + (k % 5) * 186, 1040 + (k // 5) * 72
            d.rounded_rectangle((x, y, x + 170, y + 56), 18, fill=(48, 58, 92), outline=(0, 0, 0), width=2)
            text_c(d, x + 85, y + 14, f"prompt {k + 1}", F(BOLD, 23), WHITE)
        if t >= W_at("watching"):
            pill(img, 760, 975, "…and I watch each one", ORANGE, INK, size=36, angle=3, t=t, t0=W_at("watching"))


def s_loop(img, t):
    header(img, t, T_LOOP, "The |fix", emph="fix")
    d = term_card(img, (40, 430, 1040, 900), "loop.sh  (excerpt)")
    tb = W_at("bash") - 0.1
    marks = [(0, tb), (1, W_at("Add")), (2, W_at("Add")), (3, W_at("Haiku"))]
    hi = {ln for ln, t0 in marks if t >= t0}
    for k, ln in enumerate(LOOP):
        if k in (0, 5) and t < tb:
            continue                              # the for/done wrapper arrives with "bash loop"
        if t < T_LOOP + 0.1 + k * 0.1:
            continue
        y = 510 + k * 62
        if k in hi:
            d.rectangle((60, y - 6, 1020, y + 50), fill=(60, 52, 14))
        c = LILAC if ln.lstrip().startswith(("for", "done")) else (YELLOW if "claude" in ln else WHITE)
        d.text((70, y), ln, font=F(MONO, 30), fill=c)
    pills = [("claude -p: runs once, then exits", W_at("exits") - 0.1, 540, 970, WHITE, INK),
             ("one file per call", W_at("call") - 0.1, 540, 1080, YELLOW, INK),
             ("can only Read + Edit", W_at("read", 26) - 0.1, 540, 1190, GREEN, INK)]
    for k, (txt, t0, x, y, fill, fg) in enumerate(pills):
        if t >= t0:
            pill(img, x, y, txt, fill, fg, size=42, angle=(2 if k % 2 else -2), t=t, t0=t0)


def s_race(img, t):
    header(img, t, T_RACE, "1 at a time vs |4", emph="4")
    d = ImageDraw.Draw(img)
    t1 = T_RACE + 0.15
    sp0 = FIN["seq1"][-1] / (W_at("2 minutes") + 0.3 - t1)
    t4 = W_at("36", 32) + 0.1 - FIN["par4"][-1] / sp0       # same replay speed; the lane lands on "36 seconds"
    sp = FIN["seq1"][-1] / (W_at("2 minutes") + 0.3 - t1)
    for k, (run, lab, t0, col) in enumerate([("seq1", "one at a time", t1, ORANGE), ("par4", "4 at once", t4, GREEN)]):
        y0 = 405 + k * 445
        card(img, (40, y0, 1040, y0 + 415))
        d.text((80, y0 + 20), lab, font=F(BOLD, 44), fill=col)
        n, el = tiles(img, 80, y0 + 100, FIN[run], t, t0, sp, col=col)
        if t >= t0:
            tx = f"{el * WALL[run] / FIN[run][-1]:5.1f} s"
            d.text((1000 - F(MONOB, 50).getlength(tx), y0 + 20), tx, font=F(MONOB, 50), fill=WHITE)
            d.text((80, y0 + 310), f"{n}/20 files · ${COST[run]:.3f}" if n == 20 else f"{n}/20 files", font=F(MONOB, 40),
                   fill=(200, 206, 224))
    d.text((80, 1285), f"replayed ~{WALL['seq1'] * sp / FIN['seq1'][-1]:.0f}× fast, clock = real wall time", font=F(SANS, 28), fill=GREY)
    if t >= W_at("About", 33) - 0.1:
        pill(img, 540, 1385, "~5¢ either way", YELLOW, INK, size=46, angle=-2, t=t, t0=W_at("About", 33) - 0.1)


def s_check(img, t):
    header(img, t, T_CHECK, "Did it |work?", emph="work?")
    d = ImageDraw.Draw(img)
    card(img, (40, 440, 1040, 1100))
    s = SUMS["seq1"]
    rows = [("docstrings", f"{s['docstrings']['with_docstring']}/{s['docstrings']['functions']} ✓", T_CHECK + 0.1),
            ("pytest", s["tests"] + " ✓", W_at("tests") - 0.1),
            ("git diff", f"+{s['lines_added']} / −{s['lines_removed']} · {s['changed_files']} files, all in shop/", W_at("nothing") - 0.1)]
    for k, (lab, val, t0) in enumerate(rows):
        if t >= t0:
            a = ease((t - t0) / 0.25)
            y = 490 + k * 190
            d.text((90 + 30 * (1 - a), y), lab, font=F(BOLD, 40), fill=GREY)
            d.text((90 + 30 * (1 - a), y + 56), val, font=F(MONOB, 46 if k == 2 else 54), fill=GREEN if k < 2 else WHITE)
    d.text((60, 1130), "same result in all 3 runs", font=F(BOLD, 34), fill=GREY)


def s_diff(img, t):
    header(img, t, T_DIFF, "Read the |diff", emph="diff")
    i = next(k for k, l in enumerate(DIFF) if l.startswith("+++ b/shop/discount.py"))
    raw = [l for l in DIFF[i:i + 9] if not l.startswith("@@")]
    lines = []
    for l in raw:
        while len(l) > 54:
            cut = l.rfind(" ", 0, 54)
            lines.append(l[:cut]); l = ("+" if l.startswith("+") else " ") + "       " + l[cut + 1:]
        lines.append(l)
    d = term_card(img, (40, 430, 1040, 1180), "git diff shop/discount.py")
    tc = W_at("cents", 43)
    for k, ln in enumerate(lines):
        if t < T_DIFF + 0.2 + k * 0.08:
            break
        y = 505 + k * 54
        if "cents" in ln and t >= tc:
            d.rectangle((60, y - 6, 1020, y + 44), fill=(110, 30, 30))
        d.text((70, y), ln, font=F(MONO, 26), fill=GREEN if ln.startswith("+") and not ln.startswith("+++") else (190, 196, 214))
    if t >= W_at("paise") - 0.2:
        pill(img, 265, 1250, "my shop: paise", YELLOW, INK, size=44, angle=-3, t=t, t0=W_at("paise") - 0.2)
    if t >= tc:
        pill(img, 790, 1250, "Claude: cents ×3", RED, WHITE, size=44, angle=3, t=t, t0=tc)
    if t >= W_at("The", 44.8) - 0.1:
        pill(img, 540, 1375, "you still review it", WHITE, INK, size=46, angle=-2, t=t, t0=W_at("The", 44.8) - 0.1)


def s_note(img, t):
    header(img, t, T_NOTE, "Yours |will differ", emph="will differ")
    d = ImageDraw.Draw(img)
    card(img, (40, 460, 1040, 900))
    rows = [("3 runs: 2 one at a time, 1 four at once", T_NOTE + 0.2, WHITE),
            ("costs: API-equivalent, from Claude Code", W_at("costs") - 0.1, GREY),
            ("demo repo · tests: 1 smoke test", W_at("Yours") - 0.1, GREY)]
    for k, (txt, t0, col) in enumerate(rows):
        if t >= t0:
            a = ease((t - t0) / 0.25)
            d.text((80 + 30 * (1 - a), 500 + k * 120), txt, font=F(BOLD, 40 if k == 0 else 36), fill=col)


def s_end(img, t):
    header(img, t, T_END, "Next: |CC60 #5", emph="CC60 #5")
    d = ImageDraw.Draw(img)
    card(img, (80, 520, 1000, 1180))
    text_c(d, 540, 650, "Plan mode", F(MONOB, 90), WHITE)
    text_c(d, 540, 790, "before a", F(BOLD, 70), GREY)
    text_c(d, 540, 900, "big change", F(SERIF_I, 90), YELLOW)
    pill(img, 540, 1330, "Follow for CC60 #5", YELLOW, INK, size=54, angle=-4, t=t, t0=T_END + 0.2)


SCENES = [(0, s_hook), (T_PROB, s_problem), (T_LOOP, s_loop), (T_RACE, s_race), (T_CHECK, s_check), (T_DIFF, s_diff),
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
    if i < len(SCENES) - 1:
        foot(img)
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
    ev += [(0.5 + i * 0.12, "click") for i in range(2)]
    ev += [(W_at("run") - 0.1 + f / (FIN["par4"][-1] / (W_at("loop", 4) - W_at("run") + 0.1)), "pop") for f in FIN["par4"][3::6]]
    ev += [(W_at("chat") + 0.2, "pop"), (W_at("loop", 4), "ding"), (W_at("36", 6) - 0.1, "pop"), (W_at("not") - 0.05, "buzz"), (W_at("watching"), "pop"),
           (W_at("exits") - 0.1, "pop"), (W_at("call") - 0.1, "pop"), (W_at("read", 26) - 0.1, "pop"),
           (W_at("5¢", 34), "ding"), (W_at("tests") - 0.1, "pop"), (W_at("nothing") - 0.1, "pop"),
           (W_at("paise") - 0.2, "pop"), (W_at("cents", 43), "buzz"), (W_at("The", 44.8) - 0.1, "pop"),
           (T_END + 0.2, "pop"), (TOTAL - 0.45, "whoosh")]
    return ev


def write_sfx() -> Path:
    bank = sfx_bank()
    buf = np.zeros(int(SR * (TOTAL + 1)))
    for t, name in sfx_events():
        s = bank[name]
        i = int(t * SR)
        buf[i:i + len(s)] += s[: len(buf) - i]
    st = np.clip(np.stack([buf, buf], 1) * 32767 * 0.33, -32767, 32767).astype(np.int16)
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
