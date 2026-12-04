"""Claude Code in 60s #2: "/clear cut my context 3x, the bill didn't move".

uv run --with pillow --with numpy --with cairosvg python make_short.py            -> out/cc60_context.mp4 (+ .en.srt)
uv run --with pillow --with numpy --with cairosvg python make_short.py --still 0 9 17 ...  -> out/_still_<t>.png

Every number comes from the logged `claude -p` runs in runs/ (Claude Code 2.1.333, claude-opus-5-5, one run each;
see script.md "Evidence"). No Claude spend here: the terminal is replayed from those logs and the real demo log.
Narration: audio/narration.wav + words.json. Music: CC60 #1's bed. SFX are synthesized.
Visual grammar: CC60 navy + stickers (house style, video-editor icons/sticker) + techniques borrowed from two
reference Shorts (striped context bars, tilted hard-shadow pills, active-word caption pill, dim-the-idle-panel).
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
LOG = HERE / "demo/weather-app/logs/nightly.log"
WORDS = json.loads((AUD / "words.json").read_text())
FPS, W, H = 30, 1080, 1920
TOTAL = 52.9
SR = 48000

NAVY, PANEL, PANEL2 = (14, 18, 32), (24, 30, 50), (32, 40, 66)
YELLOW, BLUE, WHITE, GREY, DIM = (255, 212, 59), (75, 139, 190), (255, 255, 255), (138, 147, 176), (58, 66, 96)
RED, GREEN, LILAC, ORANGE, TEAL, INK = (255, 95, 95), (91, 214, 138), (239, 215, 250), (246, 166, 56), (0, 90, 80), (12, 12, 16)
FD = "/usr/share/fonts/truetype/dejavu/"
BOLD, SANS, MONO, MONOB, SERIF_I = (FD + "DejaVuSans-Bold.ttf", FD + "DejaVuSans.ttf", FD + "DejaVuSansMono.ttf",
                                    FD + "DejaVuSansMono-Bold.ttf", FD + "DejaVuSerif-BoldItalic.ttf")
FOOT = "one run each · Claude Code 2.1.333 · Opus 5.5"

# ---- real numbers (runs/*.jsonl, summarise.py; resumed-run cost is cumulative, so task 2 = t2 - t1)
CTX_KEEP, CTX_CLEAR = 92_960, 32_096          # context when task 2 starts (big investigation)
COST_KEEP, COST_CLEAR = 0.6943 - 0.5786, 0.1202  # $0.116 vs $0.120
ADDED = CTX_KEEP - CTX_CLEAR                    # 60,864: consistent with the two numbers on screen
S_KEEP, S_CLEAR = 0.2178 - 0.1436, 0.1103       # short session: $0.074 vs $0.110 (+49%)

_fonts: dict = {}


def F(p: str, s: int) -> ImageFont.FreeTypeFont:
    if (p, s) not in _fonts:
        _fonts[(p, s)] = ImageFont.truetype(p, s)
    return _fonts[(p, s)]


def W_at(word: str, after: float = 0.0) -> float:
    for w, s, _ in WORDS:
        if s >= after - 0.01 and w.strip(",.?").lower().lstrip("-") == word.lower():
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
    d.text((48, 64), "CLAUDE CODE IN 60s", font=F(MONOB, 30), fill=GREY)
    d.text((48 + F(MONOB, 30).getlength("CLAUDE CODE IN 60s  "), 64), "#2", font=F(MONOB, 30), fill=YELLOW)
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
    out, g = [], []
    fix = {"move,": "move.", "here's": "Here's", "change,": "change.", "top": "Top:", "Bottom": "Bottom:",
           "first,": "first.", "worse,": "worse:", "Next,": "Next:"}
    ws = [[fix.get(w, w), s, e] for w, s, e in WORDS]
    ws = [["cost" if (w == "costs" and s < 23) else w, s, e] for w, s, e in ws]
    ws = [[w, 49.85 if w == "Next:" else s, e] for w, s, e in ws]  # whisper put it in the pause; audio onset ~49.85 s  # "small change cost", not the later "costs money"
    merged = []
    for w in ws:  # whisper splits "ninety -three": glue the hyphen pieces back
        if w[0].startswith("-") and merged:
            merged[-1] = [merged[-1][0] + w[0], merged[-1][1], w[2]]
        else:
            merged.append(w)
    nums = {"ninety-three": "93,000", "thirty-two": "32,000", "thirteen-hundred-line": "1,300-line",
            "thirty-two.": "32,000.", "thousand": "", "thousand.": "", "fifty": "50%", "percent": "",
            "twelve": "12", "slash": "/clear", "clear": ""}
    toks = []
    for i, (w, s, e) in enumerate(merged):
        k = w.lower()
        if k in ("slash",) and i + 1 < len(merged) and merged[i + 1][0].lower().startswith("clear"):
            toks.append(["/clear" + merged[i + 1][0][5:], s, merged[i + 1][2]]); continue
        if k.startswith("clear") and i > 0 and merged[i - 1][0].lower() == "slash":
            continue
        if k in ("thousand", "thousand.", "percent"):
            if toks:
                toks[-1][2] = e
                if k.endswith("."):
                    toks[-1][0] += "."
            continue
        toks.append([nums.get(k, w) if k in ("ninety-three", "thirty-two", "thirty-two.", "thirteen-hundred-line",
                                              "fifty", "twelve") else w, s, e])
    for i, w in enumerate(toks):
        g.append(w)
        weak = w[0].lower() in ("a", "the", "to", "for", "i", "in", "your", "that", "of")
        label = w[0] in ("Top:", "Bottom:")
        if not label and ((len(g) >= 4 and not weak) or len(g) == 5 or w[0].endswith((".", ",", ":", "?"))
                          or i == len(toks) - 1):
            out.append(g); g = []
    return out


PHRASES = phrases()


def captions(img: Image.Image, t: float) -> None:
    cur = None
    for i, g in enumerate(PHRASES):
        nxt = PHRASES[i + 1][0][1] if i + 1 < len(PHRASES) else g[-1][2] + 0.6
        if g[0][1] - 0.05 <= t < max(g[-1][2] + 0.3, min(nxt, g[-1][2] + 0.6)):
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
        active = k == act
        if active:
            d.rounded_rectangle((x - 14, y - 6, x + wd + 14, y + sz * 1.28), 22, fill=YELLOW)
            d.text((x + (wd - f.getlength(w)) / 2, y), w, font=f, fill=INK)
        else:
            d.text((x + (wd - f.getlength(w)) / 2, y), w, font=f, fill=WHITE, stroke_width=4, stroke_fill=(10, 12, 20))
        x += wd + gap


# ------------------------------------------------------------------ terminal replay
LOG_LINES = LOG.read_text().splitlines()
WARN_I = next(i for i, l in enumerate(LOG_LINES) if "Deprecation" in l)


def terminal(img: Image.Image, t: float, box) -> None:
    x0, y0, x1, y1 = box
    card(img, box, fill=(18, 20, 30))
    d = ImageDraw.Draw(img)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x0 + 26 + i * 34, y0 + 22, x0 + 48 + i * 34, y0 + 44), fill=c)
    d.text((x0 + 140, y0 + 18), "claude  ·  weather-app", font=F(MONOB, 26), fill=GREY)
    fm, fb = F(MONO, 30), F(MONOB, 30)
    lh = 40
    y = y0 + 80
    p1 = "> Print the whole of logs/nightly.log with cat, read all of it, tell me why the job failed."
    t_type1 = 6.25
    n = int(len(p1) * prog(t, t_type1, 1.4))
    for k, chunk in enumerate(wrap(p1[:n], 52)):
        d.text((x0 + 28, y + k * lh), chunk, font=fb, fill=WHITE)
    y += lh * 3 + 6
    if t < 7.7:
        return
    d.text((x0 + 28, y), "● Bash(cat logs/nightly.log)", font=fb, fill=GREEN)
    y += lh + 6
    # log scroll: 7.9 -> 9.6 s runs through all lines, then holds on the crash with highlights
    rows = 8
    sp = ease_io(prog(t, 7.9, 1.8))
    end = len(LOG_LINES)
    top = int(sp * (end - rows))
    for k in range(rows):
        i = top + k
        if i >= end:
            break
        line = (LOG_LINES[i][11:] if LOG_LINES[i][:4] == "2026" else LOG_LINES[i])[:56]
        col = (170, 176, 196)
        if " ERROR " in LOG_LINES[i] or LOG_LINES[i].startswith("KeyError"):
            col = RED
        if LOG_LINES[i].startswith("KeyError") and t > 9.7:
            hb = ease((t - 9.7) / 0.25)
            d.rectangle((x0 + 22, y + k * 34 - 2, x0 + 22 + (fm.getlength(line) * 0.85 + 10) * hb, y + k * 34 + 32),
                        fill=(120, 80, 10))
        d.text((x0 + 28, y + k * 34), line, font=F(MONO, 26), fill=col)
    d.text((x1 - 300, y0 + 18), f"line {min(end, top + rows):>5,}/{end:,}", font=F(MONOB, 26), fill=YELLOW)
    y += rows * 34 + 18
    if t >= 10.85:
        p2 = "> Add a c_to_k(c) helper with a test."
        n2 = int(len(p2) * prog(t, 10.85, 1.0))
        d.text((x0 + 28, y), p2[:n2], font=fb, fill=WHITE)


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


# ------------------------------------------------------------------ scenes
T_TEST, T_SPLIT, T_COST, T_WHY, T_SHORT, T_ROOM, T_RULE, T_END = 6.1, 12.7, 21.5, 24.2, 33.95, 39.3, 46.7, 49.8


def meter_row(img, t, y, label, value, frac, colour, label_col=WHITE):
    d = ImageDraw.Draw(img)
    d.text((72, y), label, font=F(BOLD, 46), fill=label_col)
    striped_bar(img, 72, y + 70, 936, 86, frac, colour)
    txt = f"{value:,} tokens"
    d.text((1008 - F(MONOB, 44).getlength(txt), y + 4), txt, font=F(MONOB, 44), fill=label_col)


def s_hook(img, t):
    header(img, t, 0, "93K → 32K |tokens", "The bill didn't move.", 1.5)
    shrink = ease_io(prog(t, 0.25, 0.85))
    clear_val = int(CTX_KEEP + (CTX_CLEAR - CTX_KEEP) * shrink)
    meter_row(img, t, 470, "Keep going", CTX_KEEP, CTX_KEEP / 100_000, RED)
    meter_row(img, t, 760, "/clear first", clear_val, clear_val / 100_000, GREEN, YELLOW)
    if t < 1.5:  # broom sweeps the bottom bar
        bx = 1000 - 700 * ease_io(prog(t, 0.25, 0.85))
        sticker(img, "broom", bx, 880, 170, t, 0.0, "sway", out_t=1.2)
    pill(img, 300, 1150, f"${COST_KEEP:.3f}", WHITE, size=60, angle=-4, t=t, t0=1.7, font=MONOB)
    pill(img, 780, 1150, f"${COST_CLEAR:.3f}", WHITE, size=60, angle=3, t=t, t0=1.85, font=MONOB)
    pill(img, 540, 1310, "SAME BILL", RED, WHITE, size=64, angle=-6, t=t, t0=2.3)
    sticker(img, "token-coins", 540, 1110, 150, t, 1.65, "bob")
    foot(img)


def s_test(img, t):
    header(img, t, T_TEST, "The |test", emph="test")
    terminal(img, t, (40, 440, 1040, 1300))
    foot(img)
    if t >= 9.75:
        pill(img, 600, 1360, f"+{ADDED:,} tokens in context", ORANGE, size=44, angle=-3, t=t, t0=9.75)


def s_split(img, t):
    header(img, t, T_SPLIT, "Same next task, |two ways", emph="two ways")
    top, bot = (40, 440, 1040, 900), (40, 950, 1040, 1410)
    card(img, top)
    card(img, bot)
    d = ImageDraw.Draw(img)
    d.text((80, 470), "KEEP GOING", font=F(BOLD, 52), fill=WHITE)
    d.text((80, 980), "/clear FIRST", font=F(MONOB, 52), fill=YELLOW)
    fill_top = ease_io(prog(t, T_SPLIT + 0.2, 1.0))
    striped_bar(img, 80, 580, 920, 90, fill_top * CTX_KEEP / 100_000, RED)
    shrink = ease_io(prog(t, 16.3, 0.8))
    v = int(CTX_KEEP + (CTX_CLEAR - CTX_KEEP) * shrink)
    striped_bar(img, 80, 1090, 920, 90, v / 100_000, GREEN if shrink > 0.5 else RED)
    big = F(MONOB, 76)
    if t >= 17.7:
        a = W_at("ninety", 17.0)
        d.text((80, 720), f"{CTX_KEEP:,}", font=big, fill=RED if t >= a else WHITE)
        d.text((80 + big.getlength(f"{CTX_KEEP:,} "), 742), "tokens in context", font=F(BOLD, 40), fill=GREY)
    if t >= 16.3:
        d.text((80, 1230), f"{v:,}", font=big, fill=GREEN if t >= 20.3 else WHITE)
        d.text((80 + big.getlength(f"{CTX_KEEP:,} "), 1252), "tokens in context", font=F(BOLD, 40), fill=GREY)
    sticker(img, "broom", 900, 1010, 150, t, 15.9, "sway")
    if t >= 20.5:
        pill(img, 820, 905, f"{CTX_KEEP / CTX_CLEAR:.1f}× smaller", YELLOW, size=50, angle=-5, t=t, t0=20.5)
    # dim the panel that isn't being talked about
    dim(img, bot, 1 - ease(prog(t, 14.9, 0.3)) if t < 17.6 else 0)
    dim(img, top, ease(prog(t, 14.9, 0.3)) * (1 - ease(prog(t, 17.6, 0.3))))
    foot(img)


def s_cost(img, t):
    header(img, t, T_COST, "Cost of that |small task", emph="small task")
    d = ImageDraw.Draw(img)
    for cx, label, cost, col, t0 in [(290, "Keep going", COST_KEEP, WHITE, 22.6), (790, "/clear first", COST_CLEAR, YELLOW, 22.8)]:
        card(img, (cx - 230, 470, cx + 230, 1180))
        text_c(d, cx, 500, label, F(BOLD, 46) if label[0] != "/" else F(MONOB, 46), col)
        sticker(img, "token-coins", cx, 760, 260, t, t0 - 0.3, "bob")
        pill(img, cx, 1040, f"${cost:.3f}", WHITE, size=66, angle=-3 if cx < 500 else 3, t=t, t0=t0, font=MONOB)
    pill(img, 540, 1300, "≈ SAME", RED, WHITE, size=80, angle=-7, t=t, t0=23.3)
    foot(img)


def s_why(img, t):
    header(img, t, T_WHY, "Why? |The cache.", emph="The cache.")
    d = ImageDraw.Draw(img)
    # old context block: cached, cheap to re-read; /clear sweeps it away; the rebuild costs money
    out = ease_io(prog(t, 30.2, 0.6))
    bx = 80 - 1100 * out
    if out < 1:
        card(img, (bx, 470, bx + 920, 860), fill=(46, 36, 70))
        d.text((bx + 40, 500), "OLD CONTEXT", font=F(BOLD, 50), fill=LILAC)
        d.text((bx + 40, 570), f"{CTX_KEEP:,} tokens", font=F(MONOB, 60), fill=WHITE)
        for k in range(4):
            d.rounded_rectangle((bx + 40, 670 + k * 40, bx + 40 + (820 - k * 130), 692 + k * 40), 10, fill=(90, 74, 130))
        pill(img, bx + 640, 520, "CACHED", GREEN, INK, size=44, angle=4, t=t, t0=25.7)
        if t >= 27.6:
            pill(img, bx + 640, 820, "re-read = cheap", WHITE, size=42, angle=-3, t=t, t0=27.6)
    sticker(img, "broom", 900 - 760 * ease_io(prog(t, 29.9, 1.0)), 700, 220, t, 29.8, "sway", out_t=31.2)
    if t >= 30.9:
        yo = int(500 + 60 * (1 - ease((t - 30.9) / 0.3)))
        card(img, (80, yo, 1000, yo + 370), fill=(60, 28, 28))
        d.text((120, yo + 30), "/clear → REBUILD", font=F(MONOB, 50), fill=WHITE)
        d.text((120, yo + 110), "the context is written", font=F(BOLD, 44), fill=(240, 200, 200))
        d.text((120, yo + 170), "to the cache again", font=F(BOLD, 44), fill=(240, 200, 200))
        sticker(img, "flame", 880, yo + 220, 200, t, 31.0, "flicker")
        pill(img, 300, yo + 330, "costs $", RED, WHITE, size=50, angle=-5, t=t, t0=32.9)
        d.text((80, 1000), "cache write: full price + extra", font=F(BOLD, 40), fill=GREY)
        d.text((80, 1056), "cache read: a fraction of it", font=F(BOLD, 40), fill=GREY)
    else:
        d.text((80, 1000), "Claude Code caches the conversation", font=F(BOLD, 40), fill=GREY)
        d.text((80, 1056), "it has already sent", font=F(BOLD, 40), fill=GREY)


def s_short(img, t):
    header(img, t, T_SHORT, "Short session? |Worse.", emph="Worse.")
    d = ImageDraw.Draw(img)
    card(img, (40, 460, 1040, 1300))
    d.text((80, 495), "Small investigation (+2.8K tokens)", font=F(BOLD, 44), fill=GREY)
    mx = 0.15
    for k, (label, cost, col, t0) in enumerate([("Keep going", S_KEEP, WHITE, 34.6), ("/clear first", S_CLEAR, YELLOW, 35.9)]):
        y = 610 + k * 270
        d.text((80, y), label, font=F(BOLD, 52) if k == 0 else F(MONOB, 52), fill=col)
        grow = ease(prog(t, t0, 0.5))
        striped_bar(img, 80, y + 80, 900, 90, grow * cost / mx, BLUE if k == 0 else RED)
        if grow > 0:
            d.text((80 + 900 * grow * cost / mx + 20, y + 92), f"${cost:.3f}", font=F(MONOB, 56), fill=WHITE)
    pill(img, 760, 1220, f"+{(S_CLEAR / S_KEEP - 1) * 100:.0f}%", RED, WHITE, size=84, angle=-7, t=t, t0=37.2)
    sticker(img, "flame", 180, 1210, 150, t, 37.3, "flicker")
    foot(img)


def s_room(img, t):
    header(img, t, T_ROOM, "What /clear is for: |room", emph="room")
    d = ImageDraw.Draw(img)
    sticker(img, "context-meter", 540, 610, 280, t, 39.6, "wobble")
    d.text((72, 800), "CONTEXT WINDOW", font=F(BOLD, 44), fill=GREY)
    fill = 0.32 + 0.68 * ease_io(prog(t, 41.9, 1.0))
    striped_bar(img, 72, 860, 936, 100, fill, ORANGE if fill < 0.85 else RED)
    if t >= 42.9:
        pill(img, 540, 900, "FULL", RED, WHITE, size=54, angle=-5, t=t, t0=42.9)
    if t >= 43.3:
        card(img, (120, 1030, 960, 1410), fill=PANEL2)
        d.text((160, 1055), "auto-compact → summary", font=F(MONOB, 40), fill=YELLOW)
        lost = ease(prog(t, 45.2, 0.5))
        for k in range(5):
            keep = k < 2
            col = (200, 206, 224) if keep else tuple(int(a + (b - a) * lost) for a, b in zip((200, 206, 224), PANEL2))
            d.rounded_rectangle((160, 1135 + k * 50, 160 + (700 - k * 70), 1160 + k * 50), 10, fill=col)
        if lost > 0:
            pill(img, 760, 1350, "details lost", RED, WHITE, size=44, angle=5, t=t, t0=45.3)


def s_rule(img, t):
    header(img, t, T_RULE, "The |rule", emph="rule")
    pill(img, 540, 700, "✓  /clear between unrelated tasks", GREEN, INK, size=50, angle=-3, t=t, t0=46.9)
    pill(img, 540, 960, "✗  /clear to cut the next bill", (230, 230, 236), INK, size=50, angle=3, t=t, t0=47.9, strike=True)
    sticker(img, "broom", 540, 1230, 220, t, 47.2, "sway")


def s_end(img, t):
    header(img, t, T_END, "Next: |#3", emph="#3")
    d = ImageDraw.Draw(img)
    card(img, (80, 520, 1000, 1220))
    sticker(img, "robot-helper", 540, 760, 300, t, 49.95, "bob")
    text_c(d, 540, 960, "Your first", F(BOLD, 70), WHITE)
    text_c(d, 540, 1050, "Claude Code skill", F(SERIF_I, 76), YELLOW)
    pill(img, 540, 1330, "Follow for #3", YELLOW, INK, size=54, angle=-4, t=t, t0=50.8)


SCENES = [(0, s_hook), (T_TEST, s_test), (T_SPLIT, s_split), (T_COST, s_cost), (T_WHY, s_why),
          (T_SHORT, s_short), (T_ROOM, s_room), (T_RULE, s_rule), (T_END, s_end)]


def frame(t: float) -> Image.Image:
    img = BG.copy().convert("RGBA")
    i = max(k for k, (t0, _) in enumerate(SCENES) if t >= t0)
    t0, fn = SCENES[i]
    fn(img, t)
    # scene change: quick slide-in of the new scene (whip feel)
    if i > 0 and t - t0 < 0.18:
        p = ease((t - t0) / 0.18)
        sh = int(140 * (1 - p))
        img = Image.alpha_composite(BG.copy().convert("RGBA"), img.transform(img.size, Image.AFFINE, (1, 0, -sh, 0, 1, 0)))
    captions(img, t)
    if t > TOTAL - 0.25:  # loop: fade into the first frame
        img = Image.blend(img, FIRST, ease((t - (TOTAL - 0.25)) / 0.25))
    return img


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
    ev += [(0.25, "sweep"), (1.5, "impact"), (1.85, "pop"), (2.3, "ding"),
           (7.7, "pop"), (9.75, "pop"), (15.9, "pop"), (16.3, "sweep"), (20.5, "pop"),
           (22.6, "pop"), (22.8, "pop"), (23.3, "ding"), (25.7, "pop"), (27.6, "pop"), (30.0, "sweep"),
           (31.0, "impact"), (32.9, "pop"), (34.6, "pop"), (35.9, "pop"), (37.2, "buzz"),
           (39.6, "pop"), (42.9, "buzz"), (45.3, "pop"), (46.9, "ding"), (47.9, "buzz"), (49.95, "pop"),
           (50.8, "pop"), (TOTAL - 0.3, "whoosh")]
    ev += [(6.25 + 1.4 * i / 30, "click") for i in range(30)]
    ev += [(10.85 + 1.0 * i / 18, "click") for i in range(18)]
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
        lines.append(f"{i}\n{ts(g[0][1])} --> {ts(g[-1][2] + 0.25)}\n{' '.join(w[0] for w in g)}\n")
    (OUT / "cc60_context.en.srt").write_text("\n".join(lines))


def mux(sfx: Path) -> Path:
    out = OUT / "cc60_context.mp4"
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
