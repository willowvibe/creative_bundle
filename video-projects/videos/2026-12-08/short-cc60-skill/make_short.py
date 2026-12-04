"""Claude Code in 60s #3: "your first Claude Code skill" - one SKILL.md changes what Claude writes.

uv run --with pillow --with numpy --with cairosvg python make_short.py            -> out/cc60_skill.mp4 (+ .en.srt)
uv run --with pillow --with numpy --with cairosvg python make_short.py --still 0 9 17 ... -> out/_still_<t>.png

Every number comes from the logged `claude -p` runs in runs/ (Claude Code 2.1.333, Opus 5.5, two run pairs) and
from demo/check.py, which scores the files Claude wrote. No Claude spend here: the terminal is replayed from those
logs and the two real TUI takes in rec/.
Narration: audio/narration.wav + words.json. Music: CC60 #1's bed. SFX are synthesized.
Visual grammar: CC60 navy + house stickers (video-editor icons/sticker) + techniques from the reference Shorts
(striped context bars, tilted hard-shadow pills, active-word caption pill, dim-the-idle-panel).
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
OUT, AUD = HERE / "out", HERE / "audio"
STICKERS = HERE.parents[3] / "video-editor/packages/core/src/video_editor_core/icons/sticker"
MUSIC = HERE.parent.parent / "2026-11-30/short-cc60-claude-md/audio/v2/music_bed.mp3"
WORDS = json.loads((AUD / "words.json").read_text())
FPS, W, H = 30, 1080, 1920
TOTAL = 49.7
SR = 48000

NAVY, PANEL, PANEL2 = (14, 18, 32), (24, 30, 50), (32, 40, 66)
YELLOW, BLUE, WHITE, GREY, DIM = (255, 212, 59), (75, 139, 190), (255, 255, 255), (138, 147, 176), (58, 66, 96)
RED, GREEN, LILAC, ORANGE, TEAL, INK = (255, 95, 95), (91, 214, 138), (239, 215, 250), (246, 166, 56), (0, 90, 80), (12, 12, 16)
FD = "/usr/share/fonts/truetype/dejavu/"
BOLD, SANS, MONO, MONOB, SERIF_I = (FD + "DejaVuSans-Bold.ttf", FD + "DejaVuSans.ttf", FD + "DejaVuSansMono.ttf",
                                    FD + "DejaVuSansMono-Bold.ttf", FD + "DejaVuSerif-BoldItalic.ttf")
FOOT = "two run pairs · Claude Code 2.1.333 · Opus 5.5"

# ---- real numbers (runs/*.jsonl + demo/check.py)
RULES_NO, RULES_YES = 0, 4          # house rules followed, of 4
WRONG_NO, WRONG_YES = 5, 0          # money cases wrong, of 5
COST_NO, COST_YES = 0.121, 0.134    # API-equivalent cost per run
BAD, GOOD = "16.9915", "16.99"      # apply_discount(19.99, 15)

_fonts: dict = {}


def F(p: str, s: int) -> ImageFont.FreeTypeFont:
    if (p, s) not in _fonts:
        _fonts[(p, s)] = ImageFont.truetype(p, s)
    return _fonts[(p, s)]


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
    if p < 0.5:
        k = Image.new("RGBA", im.size, (255, 255, 255, 0))
        k.putalpha(im.split()[3])
        im = Image.blend(k, im, clamp(p * 2))
    img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def pill(img: Image.Image, cx: float, cy: float, text: str, fill, fg=INK, size: int = 50, angle: float = 0,
         t: float = 1e9, t0: float = -1, font: str = BOLD, strike: bool = False, max_w: int = 960) -> None:
    """Neubrutalist pill: black outline, hard black offset shadow, slight tilt, pop entrance."""
    if t < t0:
        return
    sc = back((t - t0) / 0.32)
    f = F(font, size)
    while size > 22 and f.getlength(text) + size * 1.1 > max_w:
        size -= 2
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


def fit_text(d: ImageDraw.ImageDraw, x: int, y: int, s: str, max_w: int, size: int, fill, font: str = BOLD) -> None:
    """Draw text at `size`, shrinking until it fits `max_w`."""
    while size > 22:
        f = F(font, size)
        if f.getlength(s) <= max_w:
            break
        size -= 2
    d.text((x, y), s, font=F(font, size), fill=fill)


def header(img: Image.Image, t: float, t0: float, line1: str, line2: str = "", t2: float | None = None,
           emph: str = "") -> None:
    d = ImageDraw.Draw(img)
    d.text((48, 64), "CLAUDE CODE IN 60s", font=F(MONOB, 30), fill=GREY)
    d.text((48 + F(MONOB, 30).getlength("CLAUDE CODE IN 60s  "), 64), "#3", font=F(MONOB, 30), fill=YELLOW)
    a = ease((t - t0) / 0.25) if t0 > 0 else 1.0
    y = 140 + 30 * (1 - a)
    parts = line1.split("|")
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
        fit_text(d, 48, 248 + 20 * (1 - b), line2, W - 96, 74, YELLOW)


def foot(img: Image.Image) -> None:
    ImageDraw.Draw(img).text((48, 1452), FOOT, font=F(SANS, 26), fill=GREY)


# ------------------------------------------------------------------ captions (active-word pill)
def phrases() -> list[list]:
    """Group the aligned words into caption phrases.

    words.json is already aligned to the narration text (audio/align_words.py), so the words
    are in the order they are spoken. Phrases break on sentence punctuation, and otherwise
    every 4-5 words.
    """
    ws = [[w, s, e] for w, s, e in WORDS]
    out, g = [], []
    for i, w in enumerate(ws):
        g.append(w)
        weak = w[0].lower() in ("a", "the", "to", "for", "i", "in", "your", "that", "of", "it", "and", "so",
                                "with", "on", "one", "me", "same", "is", "was")
        punct = w[0].endswith((".", ",", ":", "?")) and w[0] != "Next:"  # a label, not a sentence end
        if punct or (len(g) >= 4 and not weak) or len(g) == 5 or i == len(ws) - 1:
            out.append(g)
            g = []
    # a one-word phrase reads badly on its own: fold it into the one before it
    merged: list = []
    for g in out:
        if len(g) == 1 and merged:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    return merged


PHRASES = phrases()


def cues() -> list[tuple[list, float, float]]:
    """(phrase, start, end) for each caption cue - the same timings the SRT uses."""
    out = []
    for i, g in enumerate(PHRASES):
        start = g[0][1]
        end = g[-1][2] + 0.25
        if i + 1 < len(PHRASES):
            end = min(end, PHRASES[i + 1][0][1] - 0.02)
        end = max(end, start + 0.25)
        if i + 1 < len(PHRASES):
            end = min(end, PHRASES[i + 1][0][1] - 0.02)
        out.append((g, start, end))
    return out


CUES = cues()


def captions(img: Image.Image, t: float) -> None:
    cur = None
    for g, start, end in CUES:
        if start - 0.05 <= t < end:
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
    # the active word is the last one that has started and has not yet ended
    act = -1
    for k, (_, s, e) in enumerate(cur):
        if s - 0.03 <= t < e + 0.25:
            act = k
    if act == -1:
        started = [k for k, (_, s, _) in enumerate(cur) if s - 0.03 <= t]
        act = started[-1] if started else -1
    for k, ((w, s, e), wd) in enumerate(zip(cur, widths)):
        active = k == act
        if active:
            d.rounded_rectangle((x - 14, y - 6, x + wd + 14, y + sz * 1.28), 22, fill=YELLOW)
            d.text((x + (wd - f.getlength(w)) / 2, y), w, font=f, fill=INK)
        else:
            d.text((x + (wd - f.getlength(w)) / 2, y), w, font=f, fill=WHITE, stroke_width=4, stroke_fill=(10, 12, 20))
        x += wd + gap


# ------------------------------------------------------------------ code / terminal panels
def code_block(img: Image.Image, t: float, box, lines, highlight=None, title="", t_type=0.0, size=30) -> None:
    """Dark code card with a title bar; lines fade in from `t_type` and shrink to fit the width.
    The card is sized to the content, so no dead space under the last line."""
    x0, y0, x1, y1 = box
    lh = int(size * 1.42)
    maxw = x1 - x0 - 56
    sizes = []
    for text, _ in lines:
        sz = size
        while sz > 18 and F(MONO, sz).getlength(text) > maxw:
            sz -= 1
        sizes.append(sz)
    head = 78 if title else 40
    card(img, (x0, y0, x1, y0 + head + lh * len(lines) + 20), fill=(16, 18, 28))
    d = ImageDraw.Draw(img)
    if title:
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse((x0 + 26 + i * 34, y0 + 22, x0 + 48 + i * 34, y0 + 44), fill=c)
        d.text((x0 + 140, y0 + 18), title, font=F(MONOB, 26), fill=GREY)
    y = y0 + head
    for k, (text, col) in enumerate(lines):
        appear = ease(prog(t, t_type + k * 0.10, 0.25))
        if appear <= 0:
            break
        sz = sizes[k]
        fm, fb = F(MONO, sz), F(MONOB, sz)
        c = tuple(int(a * appear + b * (1 - appear)) for a, b in zip(col, (16, 18, 28)))
        if highlight is not None and k in highlight:
            d.rounded_rectangle((x0 + 16, y - 4, x1 - 16, y + lh - 4), 8, fill=(46, 40, 18))
        d.text((x0 + 28, y), text, font=fb if col in (YELLOW, GREEN, RED) else fm, fill=c)
        y += lh


def wrap(s: str, n: int) -> list[str]:
    out, cur = [], ""
    for w in s.split(" "):
        if len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        out.append(cur)
    return out or [""]


def terminal_panel(img: Image.Image, t: float, box, prompt: str, steps, t_type=0.0, size=30) -> None:
    """A terminal card where the prompt types in (wrapped), then each step line appears."""
    x0, y0, x1, y1 = box
    card(img, box, fill=(18, 20, 30))
    d = ImageDraw.Draw(img)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x0 + 26 + i * 34, y0 + 22, x0 + 48 + i * 34, y0 + 44), fill=c)
    d.text((x0 + 140, y0 + 18), "claude  ·  pricing-app", font=F(MONOB, 26), fill=GREY)
    fb = F(MONOB, size)
    lh = int(size * 1.42)
    maxw = (x1 - x0 - 56) // max(1, int(fb.getlength("m")))
    y = y0 + 78
    n = int(len(prompt) * prog(t, t_type, 1.2))
    shown = prompt[:n]
    rows = wrap(shown, maxw)
    for k, row in enumerate(rows):
        d.text((x0 + 28 + (0 if k == 0 else 18), y + k * lh), ("> " if k == 0 else "") + row, font=fb, fill=WHITE)
    y += lh * len(rows) + 18
    for k, (label, col) in enumerate(steps):
        if t < t_type + 1.4 + k * 0.55:
            break
        d.text((x0 + 28, y), label, font=fb, fill=col)
        y += lh + 6


def big_number(img: Image.Image, cx: float, cy: float, value: str, colour, size=110, t=1e9, t0=-1,
               mono=True, strike=False) -> None:
    if t < t0:
        return
    f = F(MONOB if mono else BOLD, size)
    d = ImageDraw.Draw(img)
    bb = f.getbbox(value)
    tw = bb[2] - bb[0]
    d.text((cx - tw / 2 - bb[0], cy), value, font=f, fill=colour)
    if strike:
        w = ease((t - t0 - 0.3) / 0.35)
        if w > 0:
            d.line((cx - tw / 2, cy + size * 0.42, cx - tw / 2 + tw * w, cy + size * 0.42), fill=RED, width=9)


def shot_img(name: str) -> Image.Image:
    """A still from the real Claude Code TUI takes (rec/shots/)."""
    key = ("shot", name)
    if key not in _fonts:
        _fonts[key] = Image.open(HERE / "rec/shots" / f"{name}.png").convert("RGB")
    return _fonts[key]


def footage(img: Image.Image, name: str, box, t: float, t0: float, label: str = "", label_col=WHITE) -> None:
    """Paste a real TUI still into a framed card, scaled to fit the width, with a soft fade-in."""
    if t < t0:
        return
    x0, y0, x1, y1 = box
    a = ease(prog(t, t0, 0.25))
    src = shot_img(name)
    tw, th = src.size
    nw = x1 - x0 - 24
    nh = max(2, int(th * nw / tw))
    im = src.resize((nw, nh), Image.LANCZOS)
    card(img, (x0, y0, x0 + nw + 24, y0 + nh + 24), fill=(16, 18, 28))
    img.paste(im, (x0 + 12, y0 + 12))
    if a < 1:
        region = img.crop((x0, y0, x0 + nw + 24, y0 + nh + 24)).convert("RGB")
        img.paste(Image.blend(Image.new("RGB", region.size, NAVY), region, a), (x0, y0))
    if label:
        d = ImageDraw.Draw(img)
        fit_text(d, x0 + 12, y0 + nh + 34, label, nw, 38, label_col)


# ------------------------------------------------------------------ scenes
# scene starts, matched to the narration in audio/narration.txt (49.7 s)
T_TEST, T_A, T_B, T_FILE, T_CASES, T_RULES, T_COST, T_END = 8.0, 16.3, 20.7, 23.6, 29.85, 36.5, 44.7, 47.4


def s_hook(img, t):
    # narration: "Claude wrote me a discount function." (0-1.8) → "It returned 16.9915." (2.3-4.6)
    #             → "The right answer is 16.99." (5.3-7.3)
    header(img, t, 0, "A discount |function", emph="function")
    if t >= 2.2:
        big_number(img, 540, 310, BAD, RED, 132, t, 2.2, strike=True)
        pill(img, 540, 560, "✗  not a price", RED, WHITE, size=54, angle=-4, t=t, t0=2.7)
    card(img, (60, 650, 1020, 960))
    d = ImageDraw.Draw(img)
    for k, (text, col) in enumerate([("Claude wrote me a discount function.", WHITE),
                                     ("Same prompt. Same repo.", WHITE),
                                     ("One extra file changed the answer.", YELLOW)]):
        fit_text(d, 110, 700 + k * 80, text, 860, 42, col)
    if t >= 5.3:
        big_number(img, 540, 1010, GOOD, GREEN, 132, t, 5.3)
        pill(img, 540, 1210, "✓  the right answer", GREEN, INK, size=54, angle=3, t=t, t0=5.8)
    foot(img)


def s_test(img, t):
    # narration: "Same prompt, same repo." (8.0-9.1) → "One extra file in the project, and Claude got it right."
    #             (10.1-12.9) → "It even loaded that file on its own." (13.7-15.5)
    header(img, t, T_TEST, "The |test", emph="test")
    terminal_panel(img, t, (40, 430, 1040, 900),
                   "Add a function apply_discount(total, percent) to src/pricing/discount.py that returns the total "
                   "after a percentage discount, and add a test for it.",
                   [("● Write src/pricing/discount.py", WHITE),
                    ("● Write tests/test_discount.py", WHITE),
                    ("● Bash(PYTHONPATH=src python3 -m pytest)", WHITE)],
                   t_type=T_TEST + 0.4)
    pill(img, 540, 1000, "same prompt · same repo", YELLOW, INK, size=50, angle=-3, t=t, t0=T_TEST + 1.4)
    # the skill loads itself: the prompt never mentions it
    if t >= T_TEST + 5.6:
        footage(img, "B_skill", (40, 1100, 1040, 1330), t, T_TEST + 5.6)
        pill(img, 800, 1360, "unprompted", YELLOW, INK, size=40, angle=-5, t=t, t0=T_TEST + 6.2)
    foot(img)


def s_a(img, t):
    # narration: "Without it, Claude used plain floats." (16.3-18.2) → "Money with four decimals." (19.1-19.7)
    header(img, t, T_A, "Without the |file", emph="file")
    code_block(img, t, (40, 430, 1040, 700),
               [("def apply_discount(total, percent):", WHITE),
                ("    return total * (1 - percent / 100)", RED)],
               highlight={1}, title="src/pricing/discount.py", t_type=T_A + 0.2, size=32)
    # real TUI: the model's own answer
    footage(img, "A_result", (40, 700, 1040, 840), t, T_A + 0.9)
    pill(img, 540, 890, "plain floats", RED, WHITE, size=54, angle=-4, t=t, t0=T_A + 1.3)
    card(img, (60, 990, 1020, 1240))
    d = ImageDraw.Draw(img)
    fit_text(d, 110, 1040, "money with four decimals", 860, 48, WHITE)
    fit_text(d, 110, 1115, "isn't money", 860, 48, RED)
    sticker(img, "flame", 880, 1370, 200, t, T_A + 2.6, "flicker")
    foot(img)


def s_b(img, t):
    # narration: "With it, Decimal, rounded to the cent. Exact." (20.7-22.7)
    header(img, t, T_B, "With the |file", emph="file")
    code_block(img, t, (40, 430, 1040, 700),
               [("from decimal import ROUND_HALF_UP, Decimal", YELLOW),
                ("def apply_discount(total: Decimal, percent: Decimal) -> Decimal:", WHITE),
                ("    ...quantize(CENT, rounding=ROUND_HALF_UP)", GREEN)],
               highlight={0, 2}, title="src/pricing/discount.py", t_type=T_B + 0.2, size=30)
    footage(img, "B_result", (40, 700, 1040, 840), t, T_B + 0.9)
    big_number(img, 540, 870, GOOD, GREEN, 104, t, T_B + 1.3)
    pill(img, 540, 1040, "Decimal · rounded to the cent", GREEN, INK, size=48, angle=-3, t=t, t0=T_B + 1.7)
    # the house rules the skill made Claude follow
    card(img, (60, 1140, 1020, 1400), fill=(30, 60, 44))
    d = ImageDraw.Draw(img)
    for k, (text, col) in enumerate([("✓  Decimal, never float", GREEN),
                                     ("✓  rounded half up to the cent", GREEN),
                                     ("✓  type hints + validation", GREEN)]):
        fit_text(d, 110, 1185 + k * 68, text, 860, 46, col)
    foot(img)
    foot(img)


def s_file(img, t):
    header(img, t, T_FILE, "That file is a |skill", emph="skill")
    lines = [
        ("---", GREY),
        ("name: pricing-house-style", YELLOW),
        ("description: Use whenever you write or change", YELLOW),
        ("  code in this pricing app - money handling,", YELLOW),
        ("  function style and error rules.", YELLOW),
        ("---", GREY),
        ("", GREY),
        ("# House style for the pricing app", WHITE),
        ("", GREY),
        ("## 1. Money is Decimal, never float", GREEN),
        ("## 2. Round money to 2 dp, half up", GREEN),
        ("## 3. Every public function has type hints", GREEN),
        ("## 4. Discount helpers validate and export", GREEN),
    ]
    lh = 44
    card(img, (40, 430, 1040, 430 + 78 + lh * len(lines) + 20), fill=(16, 18, 28))
    d = ImageDraw.Draw(img)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((66 + i * 34, 452, 88 + i * 34, 474), fill=c)
    d.text((180, 448), ".claude/skills/pricing-house-style/SKILL.md", font=F(MONOB, 26), fill=GREY)
    y = 508
    for k, (text, col) in enumerate(lines):
        if t < T_FILE + 0.3 + k * 0.09:
            break
        d.text((66, y), text, font=F(MONO, 30), fill=col)
        y += lh
    pill(img, 540, 1180, "one folder · one SKILL.md", YELLOW, INK, size=50, angle=-3, t=t, t0=T_FILE + 1.9)
    sticker(img, "helper", 540, 1310, 150, t, T_FILE + 2.1, "bob")
    foot(img)


def s_cases(img, t):
    header(img, t, T_CASES, "It wasn't just |style", emph="style")
    d = ImageDraw.Draw(img)
    d.text((490, 430), "NO SKILL", font=F(MONOB, 34), fill=RED)
    d.text((790, 430), "WITH SKILL", font=F(MONOB, 34), fill=GREEN)
    rows = [("19.99 - 15%", "16.9915", "16.99"),
            ("0.05 - 50%", "0.025", "0.03"),
            ("99.99 - 33%", "66.9932…", "66.99")]
    # narration: "Five money cases." (29.7-31.0) → "Without the skill, all five wrong." (32.2-33.6)
    #             → "With it, all five right." (34.5-35.6)
    y = 500
    for k, (inp, bad, good) in enumerate(rows):
        if t < T_CASES + 0.2 + k * 0.5:
            break
        d.text((72, y), inp, font=F(MONOB, 42), fill=GREY)
        d.text((490, y), bad, font=F(MONOB, 42), fill=RED)
        d.text((790, y), good, font=F(MONOB, 42), fill=GREEN)
        y += 76
    card(img, (40, 760, 1040, 1050))
    d.text((80, 795), "money cases wrong", font=F(BOLD, 48), fill=WHITE)
    big_number(img, 300, 870, f"{WRONG_NO}/5", RED, 104, t, T_CASES + 2.5)
    if t >= T_CASES + 4.8:
        d.text((540, 890), "→", font=F(BOLD, 76), fill=GREY)
        big_number(img, 790, 870, f"{WRONG_YES}/5", GREEN, 104, t, T_CASES + 4.8)
    pill(img, 540, 1150, "house rules followed: 0 of 4  →  4 of 4", YELLOW, INK, size=48, angle=-3, t=t, t0=T_CASES + 5.6)
    sticker(img, "token-coins", 190, 1390, 140, t, T_CASES + 5.8, "bob")
    foot(img)


def s_rules(img, t):
    header(img, t, T_RULES, "Write your |rules down", emph="rules down")
    # narration: "So write your rules down." (36.5-37.3) → "Decimal for money. Round half up. Type hints."
    #             (38.1-40.8) → "One file, and Claude Code follows them every time." (41.6-43.9)
    items = [("Decimal for money", GREEN), ("Round half up", GREEN), ("Type hints", GREEN)]
    # each card lights up on its own spoken line: "Decimal for money" 38.1, "Round half up" 39.0, "Type hints" 40.6
    at = (38.05, 38.95, 40.55)
    for k, (text, col) in enumerate(items):
        y = 450 + k * 170
        on = t >= at[k]
        card(img, (60, y, 1020, y + 120), fill=PANEL if on else (26, 30, 46))
        d = ImageDraw.Draw(img)
        if on:
            d.text((100, y + 26), "✓", font=F(BOLD, 62), fill=col)
            d.text((190, y + 32), text, font=F(BOLD, 54), fill=WHITE)
        else:
            d.text((190, y + 32), text, font=F(BOLD, 54), fill=(86, 94, 122))
    pill(img, 540, 1030, "one file · Claude follows them every time", YELLOW, INK, size=50, angle=-3,
         t=t, t0=41.55)
    sticker(img, "robot-helper", 540, 1270, 260, t, 41.75, "bob")
    foot(img)


def s_cost(img, t):
    # narration: "It cost eleven percent more per run." (44.8-46.6)
    header(img, t, T_COST, "The |price", emph="price")
    d = ImageDraw.Draw(img)
    card(img, (40, 460, 1040, 880))
    for k, (label, value, col, t0) in enumerate([("no skill", COST_NO, GREY, T_COST + 0.1),
                                                 ("with skill", COST_YES, WHITE, T_COST + 0.5)]):
        y = 520 + k * 180
        d.text((90, y), label, font=F(BOLD, 50), fill=col)
        if t < t0:
            continue
        d.text((100, y + 70), f"${value:.3f}", font=F(MONOB, 72), fill=WHITE)
        d.text((470, y + 92), "per run", font=F(BOLD, 44), fill=GREY)
    pill(img, 540, 980, "+11% per run", ORANGE, INK, size=68, angle=-5, t=t, t0=T_COST + 0.9)
    card(img, (60, 1100, 1020, 1300))
    fit_text(d, 110, 1145, "Worth it for four correct rules", 860, 48, GREEN)
    fit_text(d, 110, 1220, "and five right prices", 860, 48, GREEN)
    sticker(img, "token-coins", 250, 1385, 130, t, T_COST + 1.1, "bob")
    foot(img)


def s_end(img, t):
    header(img, t, T_END, "Next: |MCP server", emph="MCP server")
    d = ImageDraw.Draw(img)
    card(img, (80, 500, 1000, 1180))
    sticker(img, "robot-helper", 540, 730, 290, t, T_END + 0.15, "bob")
    text_c(d, 540, 930, "Build an", F(BOLD, 70), WHITE)
    text_c(d, 540, 1020, "MCP server", F(SERIF_I, 76), YELLOW)
    pill(img, 540, 1290, "Full tutorial ↓", YELLOW, INK, size=54, angle=-4, t=t, t0=T_END + 0.95)


SCENES = [(0, s_hook), (T_TEST, s_test), (T_A, s_a), (T_B, s_b), (T_FILE, s_file),
          (T_CASES, s_cases), (T_RULES, s_rules), (T_COST, s_cost), (T_END, s_end)]


def frame(t: float) -> Image.Image:
    img = BG.copy().convert("RGBA")
    i = max(k for k, (t0, _) in enumerate(SCENES) if t >= t0)
    t0, fn = SCENES[i]
    fn(img, t)
    # No frame transition: a slide pushes a long headline off the frame edge, a cross-fade
    # shows two headlines at once, and a dip-to-navy leaves a blank flash. A hard cut is
    # clean; each scene's own entrance (header, pills, stickers, code lines) carries the motion.
    captions(img, t)
    if t > TOTAL - 0.4:  # fade the end card to black so the loop restles cleanly
        img = Image.blend(img, Image.new("RGBA", img.size, NAVY + (255,)), ease((t - (TOTAL - 0.4)) / 0.4))
    return img


FIRST: Image.Image


def render(stills: list[float] | None = None) -> None:
    global FIRST
    FIRST = BG.copy().convert("RGBA")
    s_hook(FIRST, 0.0)
    captions(FIRST, 0.0)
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
    ev += [(0.1, "impact"), (2.2, "pop"), (2.7, "buzz"), (5.3, "pop"), (5.8, "ding"),
           (T_TEST + 0.5, "click"), (T_TEST + 1.4, "pop"), (T_TEST + 5.6, "pop"), (T_TEST + 6.2, "ding"),
           (T_A + 0.4, "pop"), (T_A + 1.3, "buzz"), (T_A + 2.6, "pop"),
           (T_B + 0.6, "pop"), (T_B + 1.3, "ding"), (T_B + 1.7, "pop"),
           (T_FILE + 0.3, "click"), (T_FILE + 1.9, "pop"),
           (T_CASES + 2.5, "buzz"), (T_CASES + 4.8, "ding"), (T_CASES + 5.6, "pop"), (T_CASES + 5.8, "pop"),
           (T_RULES + 0.4, "ding"), (T_RULES + 1.1, "pop"), (T_RULES + 1.8, "pop"), (T_RULES + 5.2, "pop"),
           (T_COST + 0.2, "pop"), (T_COST + 0.7, "pop"), (T_COST + 1.2, "ding"), (T_COST + 1.4, "pop"),
           (T_END + 0.15, "pop"), (T_END + 0.95, "pop"), (TOTAL - 0.3, "whoosh")]
    ev += [(T_TEST + 0.5 + 1.2 * i / 24, "click") for i in range(24)]
    ev += [(T_FILE + 0.3 + 0.09 * i, "click") for i in range(14)]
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
    """Manual captions: each cue ends where the next one starts, so no cue overlaps."""
    lines = []
    for i, (g, start, end) in enumerate(CUES):
        lines.append(f"{i + 1}\n{ts(start)} --> {ts(end)}\n{' '.join(w[0] for w in g)}\n")
    (OUT / "cc60_skill.en.srt").write_text("\n".join(lines))


def mux(sfx: Path) -> Path:
    out = OUT / "cc60_skill.mp4"
    fc = (f"[2:a]atrim=5:{5 + TOTAL},asetpts=PTS-STARTPTS,volume=-17dB,afade=t=in:d=0.4,"
          f"afade=t=out:st={TOTAL - 1.2}:d=1.2[mus];"
          "[1:a]apad,asplit=2[nar][sc];"
          "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[duck];"
          "[nar][duck][3:a]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-15:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "_video.mp4"), "-i", str(AUD / "narration.wav"),
                    "-i", str(MUSIC), "-i", str(sfx), "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                    "-t", f"{TOTAL:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", str(out)], check=True)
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
