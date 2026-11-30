"""Claude Code in 60s #1 (v2): CLAUDE.md, from real screen recordings, with a race hook, zooms, whips, SFX, music.

uv run --with pillow --with numpy python make_short_v2.py            -> out/cc60_claude_md_v2.mp4 (+ .en.srt)
uv run --with pillow --with numpy python make_short_v2.py --still 3 16.6 ...   -> out/_v2_still_<t>.png

Sources (rec/, untracked): real interactive Claude Code 2.1.325 sessions recorded from xterm on a hidden X display
(2160x2080, 30 fps), typed through tmux, in an isolated copy of demo/weather-app (no CLAUDE.md above it):
  takeA.mkv  no CLAUDE.md    Enter at 3.87 s, "Worked for 22s"  (4 tool calls, 2 failed then 3 passed)
  takeB.mkv  with CLAUDE.md  Enter at 3.86 s, "Cogitated for 6s" (1 tool call, 3 passed)
  takeC.mkv  /init           Enter at 2.16 s, "Cooked for 23s"  (wrote CLAUDE.md incl. "Always set WEATHER_OFFLINE=1")
  takeD.mkv  nano: typing the CLAUDE.md line
Every number on screen is read off those recordings. Narration: audio/v2/narration.wav (+ words.json).
Music: audio/v2/music_bed.mp3 (PoYo, generated for this video). SFX are synthesized here.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REC, OUT, AUD = HERE / "rec", HERE / "out", HERE / "audio" / "v2"
WORDS = json.loads((AUD / "words.json").read_text())
FPS, W, H = 30, 1080, 1920
SW, SH = 2160, 2080                       # source size
TOTAL = 46.40
NAVY, PANEL, YELLOW, BLUE, WHITE = (14, 18, 32), (22, 27, 46), (255, 212, 59), (75, 139, 190), (255, 255, 255)
GREY, RED, GREEN, DIM = (138, 147, 176), (255, 95, 95), (91, 214, 138), (58, 66, 96)
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
PX, PY, PW, PH = 24, 420, 1032, 1000      # main screen panel
RACE = [(24, 420, 1032, 490), (24, 930, 1032, 490)]
CAP_Y = 1480
_fonts: dict = {}


def F(p: str, s: int) -> ImageFont.FreeTypeFont:
    if (p, s) not in _fonts:
        _fonts[p, s] = ImageFont.truetype(p, s)
    return _fonts[p, s]


def ease(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp_keys(keys: list[tuple], t: float) -> tuple:
    """keys: [(t, *vals)] -> eased interpolation of vals at t."""
    if t <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            k = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
            return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]


def lin_keys(keys: list[tuple[float, float]], t: float) -> float:
    """Piecewise-linear video time -> recording time."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if a <= t <= b:
            return x + (y - x) * (t - a) / max(1e-6, b - a)
    return keys[-1][1]


# ---------------------------------------------------------------- source frames
class Reader:
    """Streams frames of one recording forward from t0; get(t) returns the frame at recording time t (t >= t0)."""

    def __init__(self, take: str, t0: float):
        self.t0 = max(0.0, t0)
        self.p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", f"{self.t0:.3f}", "-i", str(REC / f"{take}.mkv"), "-vf", f"fps={FPS}",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.idx, self.img = -1, None

    def get(self, t: float) -> Image.Image:
        want = max(0, round((t - self.t0) * FPS))
        while self.idx < want:
            buf = self.p.stdout.read(SW * SH * 3)
            if len(buf) < SW * SH * 3:
                break  # past the end: keep the last frame
            self.img = Image.frombuffer("RGB", (SW, SH), buf, "raw", "RGB", 0, 1)
            self.idx += 1
        return self.img

    def close(self) -> None:
        self.p.kill()


def cam_crop(src: Image.Image, cx: float, cy: float, w: float, pw: int, ph: int,
             ymin: int = 230, ymax: int = 1890) -> tuple[Image.Image, tuple[float, float, float]]:
    w = min(w * 0.72, SW)     # keys were authored on the full width; 0.72 = tighter, readable text
    h = w * ph / pw
    if h > ymax - ymin:
        h = ymax - ymin
        w = h * pw / ph
    x0 = 0.0                  # terminal text is left-aligned: always keep the left edge
    y0 = min(max(cy - h / 2, ymin), ymax - h)
    img = src.resize((pw, ph), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))
    return img, (x0, y0, pw / w)


def rounded(img: Image.Image, r: int = 26) -> Image.Image:
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), r, fill=255)
    out = Image.new("RGBA", img.size)
    out.paste(img, (0, 0), m)
    return out


# ---------------------------------------------------------------- drawing
def headline(d: ImageDraw.ImageDraw, small: str, big: str, sub: str = "", small_col=BLUE, big_col=YELLOW,
             pop: float = 1.0) -> None:
    d.text((W // 2, 110), small, font=F(BOLD, 42), fill=small_col, anchor="mm")
    size = int(96 * (1.0 + 0.25 * (1 - ease(pop))))
    d.text((W // 2, 220), big, font=F(BOLD, size), fill=big_col, anchor="mm")
    if sub:
        d.text((W // 2, 322), sub, font=F(SANS, 42), fill=WHITE, anchor="mm")


def pill(d: ImageDraw.ImageDraw, x: float, y: float, text: str, col, size: int = 54, pop: float = 1.0,
         fill=NAVY, anchor_center: bool = True) -> None:
    s = int(size * (0.6 + 0.4 * ease(pop) + 0.12 * math.sin(math.pi * min(1, pop))))
    f = F(BOLD, max(8, s))
    tw = d.textlength(text, font=f)
    bx, by = (x - tw / 2 - s * 0.6, y - s * 0.85) if anchor_center else (x, y - s * 0.85)
    d.rounded_rectangle((bx, by, bx + tw + s * 1.2, by + s * 1.7), radius=int(s * 0.85), fill=fill, outline=col,
                        width=5)
    d.text((bx + s * 0.6 + tw / 2, by + s * 0.85), text, font=f, fill=col, anchor="mm")


def src_box(d: ImageDraw.ImageDraw, geo, ox: int, oy: int, sx0, sy0, sx1, sy1, col, alpha_fill=None) -> None:
    """Draw a highlight around a source-coordinate rectangle, inside a panel placed at (ox, oy)."""
    x0, y0, s = geo
    box = (ox + (sx0 - x0) * s, oy + (sy0 - y0) * s, ox + (sx1 - x0) * s, oy + (sy1 - y0) * s)
    d.rounded_rectangle(box, radius=12, outline=col, width=6)


# ---------------------------------------------------------------- shots
@dataclass
class Shot:
    t0: float
    t1: float
    take: str | None
    tmap: list                     # [(video_t, rec_t)]
    cam: list                      # [(video_t, cx, cy, w)]
    head: Callable                 # (d, t) -> None
    over: Callable | None = None   # (img, d, t, geo) -> None
    whip: bool = True
    shake: list = field(default_factory=list)  # video times of a shake
    ymin: int = 230
    ymax: int = 1890


def W_at(word: str, after: float = 0.0) -> float:
    for w, s, _ in WORDS:
        if w.strip(".,:?").lower() == word.lower() and s >= after - 0.01:
            return s
    raise KeyError(word)


A_E, B_E, C_E = 3.87, 3.86, 2.16
RACE_PRE = 2.6          # race starts 2.6 s after Enter (first frame already shows B's tool call), then runs at 2x
B_DONE_V = 1.70         # B done: its timer reads 6.0 s ("Cogitated for 6s"; "3 passed" is on screen at rec 9.4)
A_FAIL_V = 4.27         # A "2 failed" summary (rec 15.0)


def race_frame(t: float, ra: Reader, rb: Reader) -> Image.Image:
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    headline(d, "CLAUDE CODE IN 60s · #1", "Same prompt.", "same repo · 2× speed")
    tA, tB = A_E + RACE_PRE + 2 * t, B_E + RACE_PRE + 2 * t
    # A: follow the output down the screen; B: the top of the screen holds everything
    ca = lerp_keys([(0, 1080, 560, 1640), (1.9, 1080, 900, 1640), (3.9, 1080, 1500, 1640)], t)
    cb = (900, 560, 1500)
    for i, (rd, tt, (cx, cy, cw), (ox, oy, pw, ph)) in enumerate(
            ((ra, tA, ca, RACE[0]), (rb, tB, cb, RACE[1]))):
        jx = 0
        if i == 0 and A_FAIL_V <= t <= A_FAIL_V + 0.35:
            jx = 16 * math.sin((t - A_FAIL_V) * 70) * (1 - (t - A_FAIL_V) / 0.35)
        pan, geo = cam_crop(rd.get(tt), cx + jx, cy, cw, pw, ph)
        img.paste(rounded(pan), (ox, oy), rounded(pan))
        done_b = i == 1 and t >= B_DONE_V
        fail_a = i == 0 and t >= A_FAIL_V
        col = RED if i == 0 else GREEN
        d.rounded_rectangle((ox, oy, ox + pw, oy + ph), radius=26, outline=(col if (done_b or fail_a) else DIM),
                            width=6 if (done_b or fail_a) else 3)
        tag = "✗  NO CLAUDE.md" if i == 0 else "✓  WITH CLAUDE.md"
        pill(d, ox + 24, oy + 52, tag, col, size=34, anchor_center=False)
        secs = min(RACE_PRE + 2 * t, 6.0) if i == 1 else RACE_PRE + 2 * t
        timer = f"{secs:4.1f} s"
        f = F(MONOB, 56)
        tw = d.textlength(timer, font=f)
        d.rounded_rectangle((ox + pw - tw - 56, oy + 18, ox + pw - 18, oy + 96), radius=20, fill=NAVY)
        d.text((ox + pw - 37 - tw / 2, oy + 57), timer, font=f, fill=GREEN if done_b else WHITE, anchor="mm")
        if done_b:
            pill(d, ox + pw / 2, oy + ph / 2 + 60, "✓ 3 passed · 6 s", GREEN, 64, pop=(t - B_DONE_V) / 0.18)
        if fail_a:
            pill(d, ox + pw / 2, oy + ph / 2 + 60, "✗ 2 failed", RED, 64, pop=(t - A_FAIL_V) / 0.18)
    return img


def build_shots() -> list[Shot]:
    S: list[Shot] = []
    no = lambda s, b, sub="", p=1.0: (lambda d, t: headline(d, s, b, sub, RED, YELLOW, p))  # noqa: E731

    # A: without CLAUDE.md -------------------------------------------------------------------------------------------
    def head_a(d, t):
        if t < 16.40:
            headline(d, "WITHOUT CLAUDE.md", "Runs plain pytest", "", RED, pop=(t - 10.1) / 0.2)
        elif t < 18.2:
            headline(d, "WITHOUT CLAUDE.md", "2 tests time out", "API only on the office VPN", RED, pop=(t - 16.4) / 0.2)
        elif t < 22.30:
            headline(d, "WITHOUT CLAUDE.md", "Digs for the fix", "", RED, pop=(t - 18.2) / 0.2)
        else:
            headline(d, "WITHOUT CLAUDE.md", "22 s · 4 tool calls", "", RED, RED, pop=(t - 22.3) / 0.2)

    S.append(Shot(10.10, 16.40, "takeA",
                  [(10.10, 7.0), (12.95, 9.7), (16.40, 15.1)],
                  [(10.10, 1080, 800, 2000), (12.40, 1000, 1150, 1800), (12.62, 760, 1420, 1250),
                   (13.40, 760, 1420, 1250), (13.80, 1080, 1250, 2160), (16.40, 1080, 1300, 2160)], head_a))

    def over_fail(img, d, t, geo):
        src_box(d, geo, PX, PY, 100, 1600, 2120, 1735, RED)
    S.append(Shot(16.40, 18.20, "takeA", [(16.40, 15.1), (18.20, 15.6)],
                  [(16.40, 1080, 1300, 2160), (16.58, 1120, 1640, 1500), (18.20, 1120, 1640, 1450)], head_a, over_fail,
                  whip=False, shake=[16.56]))

    def over_doc(img, d, t, geo):
        if 19.55 <= t <= 20.55:
            src_box(d, geo, PX, PY, 100, 1268, 2000, 1318, YELLOW)
    S.append(Shot(18.20, 21.60, "takeA", [(18.20, 16.2), (19.50, 19.1), (20.50, 20.2), (21.60, 22.0)],
                  [(18.20, 1080, 1000, 2100), (19.30, 1080, 1100, 1900), (19.55, 1050, 1300, 1250),
                   (20.55, 1050, 1300, 1300), (20.85, 1080, 1100, 2160), (21.60, 1080, 1100, 2160)], head_a, over_doc))

    def over_done(img, d, t, geo):
        if t >= 22.30:
            src_box(d, geo, PX, PY, 0, 1785, 470, 1830, RED)
        if t >= W_at("four", 23.0):
            pill(d, W // 2, PY + 260, "4 tool calls", RED, 70, pop=(t - W_at("four", 23.0)) / 0.18)
    S.append(Shot(21.60, 24.90, "takeA", [(21.60, 22.0), (22.30, 26.7), (24.90, 26.8)],
                  [(21.60, 1080, 1100, 2160), (22.10, 1080, 1300, 2160), (22.35, 700, 1700, 1300),
                   (24.90, 700, 1720, 1200)], head_a, over_done, whip=False))

    # D: the fix in nano ---------------------------------------------------------------------------------------------
    def over_flag(img, d, t, geo):
        if t >= W_at("flag", 27.0) - 0.15:
            src_box(d, geo, PX, PY, 540, 140, 1385, 192, YELLOW)
    S.append(Shot(24.90, 28.50, "takeD", [(24.90, 1.4), (27.90, 5.9), (28.50, 6.3)],
                  [(24.90, 900, 500, 1800), (26.20, 800, 400, 1500), (27.50, 900, 300, 1300),
                   (27.75, 960, 170, 1050), (28.50, 960, 170, 1000)],
                  lambda d, t: headline(d, "THE FIX", "Add one line", "to CLAUDE.md", BLUE, pop=(t - 24.9) / 0.2),
                  over_flag, ymin=0, ymax=1880))

    # B: with CLAUDE.md ----------------------------------------------------------------------------------------------
    def head_b(d, t):
        if t < W_at("three", 30.0):
            headline(d, "WITH CLAUDE.md", "Same prompt.", "", GREEN, pop=(t - 28.5) / 0.2)
        else:
            headline(d, "WITH CLAUDE.md", "6 s · 1 tool call", "was 22 s · 4 tool calls", GREEN, GREEN,
                     pop=(t - W_at("three", 30.0)) / 0.2)

    def over_b(img, d, t, geo):
        tp = W_at("three", 30.0)
        if W_at("one", 29.5) - 0.1 <= t < tp:
            src_box(d, geo, PX, PY, 0, 378, 1340, 425, BLUE)
        if t >= tp:
            src_box(d, geo, PX, PY, 80, 612, 520, 660, GREEN)
            pill(d, W // 2, PY + PH - 170, "✓ 3 passed", GREEN, 72, pop=(t - tp) / 0.18)
    S.append(Shot(28.50, 31.95, "takeB", [(28.50, 3.3), (29.75, 6.7), (30.45, 9.5), (31.95, 10.4)],
                  [(28.50, 1080, 560, 1700), (29.60, 1000, 500, 1600), (29.82, 760, 420, 1300),
                   (30.30, 760, 450, 1300), (30.50, 640, 600, 1150), (31.95, 640, 600, 1100)], head_b, over_b))

    # tips card -----------------------------------------------------------------------------------------------------
    S.append(Shot(31.95, 38.95, None, [], [], lambda d, t: headline(d, "WHAT TO PUT IN IT", "CLAUDE.md",
                                                                       "Claude reads it every session", BLUE,
                                                                       pop=(t - 31.95) / 0.2)))

    # C: /init ------------------------------------------------------------------------------------------------------
    def head_c(d, t):
        if t < 42.10:
            headline(d, "DON'T HAVE ONE?", "/init", "Claude writes the first draft", BLUE, pop=(t - 38.95) / 0.2)
        else:
            headline(d, "DON'T HAVE ONE?", "It found the fix", "", BLUE, GREEN, pop=(t - 42.1) / 0.2)

    def over_c(img, d, t, geo):
        if 40.0 <= t < 41.95:
            pill(d, W - 150, PY + 80, "▶▶ 12×", WHITE, 40)
        if t >= 42.10:
            src_box(d, geo, PX, PY, 190, 145, 2000, 192, GREEN)
    S.append(Shot(38.95, 44.30, "takeC", [(38.95, 1.3), (39.95, 2.12), (40.0, 2.3), (41.95, 25.9), (44.30, 26.0)],
                  [(38.95, 0, 1720, 1250), (39.45, 0, 1740, 1050), (39.95, 0, 1740, 1050),
                   (40.15, 1080, 1060, 2160), (41.95, 1080, 1060, 2160), (42.15, 1100, 200, 1350),
                   (44.30, 1100, 200, 1300)], head_c, over_c, ymin=0, ymax=2080))
    return S


def tips_panel(t: float) -> Image.Image:
    p = Image.new("RGB", (PW, PH), PANEL)
    d = ImageDraw.Draw(p)
    items = [(W_at("Put", 34.0), "✓  your test command"), (W_at("build", 35.5), "✓  build / run steps"),
             (W_at("mistakes", 37.0), "✓  mistakes it keeps"), (W_at("mistakes", 37.0), "     making")]
    d.text((PW // 2, 110), "CLAUDE.md", font=F(MONOB, 64), fill=YELLOW, anchor="mm")
    d.text((PW // 2, 190), "loaded at the start of every session", font=F(SANS, 40), fill=GREY, anchor="mm")
    y = 330
    for ts_, txt in items:
        if t >= ts_:
            k = ease((t - ts_) / 0.2)
            d.text((80 + 60 * (1 - k), y), txt, font=F(BOLD, 62), fill=WHITE)
        y += 110
    return p


def end_frame(t: float) -> Image.Image:
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    headline(d, "CLAUDE CODE IN 60s", "Follow for #2", "", BLUE, pop=(t - 44.3) / 0.2)
    p = Image.new("RGB", (PW, PH), PANEL)
    pd = ImageDraw.Draw(p)
    pd.text((PW // 2, 260), "#2 · Friday", font=F(BOLD, 70), fill=YELLOW, anchor="mm")
    pd.text((PW // 2, 400), "Stop burning", font=F(BOLD, 96), fill=WHITE, anchor="mm")
    pd.text((PW // 2, 520), "your context", font=F(BOLD, 96), fill=WHITE, anchor="mm")
    pd.text((PW // 2, 660), "/clear  ·  subagents", font=F(MONOB, 52), fill=GREY, anchor="mm")
    img.paste(rounded(p), (PX, PY), rounded(p))
    return img


def slam_frame(t: float, bg: Image.Image) -> Image.Image:
    img = bg.filter(ImageFilter.GaussianBlur(10))
    img = Image.blend(img, Image.new("RGB", (W, H), NAVY), 0.55)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, PY - 10), fill=NAVY)
    headline(d, "THE ONLY DIFFERENCE", "One line", "", BLUE)
    t1, t2 = W_at("one", 7.5), W_at("Claude", 8.3)
    if t >= t1:
        k = ease((t - t1) / 0.14)
        d.text((W // 2, 800), "ONE LINE", font=F(BOLD, int(190 * (1.5 - 0.5 * k))), fill=WHITE, anchor="mm")
    if t >= t2:
        k = ease((t - t2) / 0.14)
        d.text((W // 2, 1060), "CLAUDE.md", font=F(MONOB, int(150 * (1.5 - 0.5 * k))), fill=YELLOW, anchor="mm")
    return img


# ---------------------------------------------------------------- render loop
def render(stills: list[float] | None = None):
    shots = build_shots()
    n = round(TOTAL * FPS)
    times = [i / FPS for i in range(n)] if stills is None else sorted(stills)
    enc = None
    if stills is None:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
                                "-pix_fmt", "yuv420p", str(OUT / "_v2_video.mp4")], stdin=subprocess.PIPE)
    readers: dict = {}
    race_last, last_panel, race0 = None, None, None
    cur = None
    for t in times:
        if t < 6.45:                                    # race
            if "race" not in readers:
                readers["race"] = (Reader("takeA", A_E + RACE_PRE), Reader("takeB", B_E + RACE_PRE))
            img = race_frame(t, *readers["race"])
            race_last = img
            if race0 is None:
                race0 = img.copy()
        elif t < 10.10:                                 # slam
            if race_last is None:
                race_last = race_frame(6.4, Reader("takeA", A_E + RACE_PRE + 12.8), Reader("takeB", B_E + RACE_PRE + 12.8))
            img = slam_frame(t, race_last)
            last_panel = img.crop((PX, PY, PX + PW, PY + PH))
        elif t >= TOTAL - 0.30:                         # loop: back to the race start
            if race0 is None:
                race0 = race_frame(0.0, Reader("takeA", A_E + RACE_PRE), Reader("takeB", B_E + RACE_PRE))
            img = race0
        elif t >= 44.30:
            img = end_frame(t)
        else:
            sh = next(s for s in shots if s.t0 <= t < s.t1)
            if sh is not cur:
                if cur is not None and cur.take and cur.take in readers:
                    readers.pop(cur.take).close()
                cur = sh
                if sh.take:
                    readers[sh.take] = Reader(sh.take, lin_keys(sh.tmap, t) - 0.05)
            img = Image.new("RGB", (W, H), NAVY)
            d = ImageDraw.Draw(img)
            sh.head(d, t)
            geo = None
            if sh.take:
                cx, cy, cw = lerp_keys(sh.cam, t)
                for s0 in sh.shake:
                    if s0 <= t <= s0 + 0.35:
                        cx += 18 * math.sin((t - s0) * 70) * (1 - (t - s0) / 0.35)
                pan, geo = cam_crop(readers[sh.take].get(lin_keys(sh.tmap, t)), cx, cy, cw, PW, PH, sh.ymin, sh.ymax)
            else:
                pan = tips_panel(t)
            k = (t - sh.t0) / 0.24
            if sh.whip and k < 1 and last_panel is not None:   # whip-pan: old slides out left, new slides in
                e = ease(k)
                blur = max(1, int(30 * math.sin(math.pi * k)))
                comp = Image.new("RGB", (PW, PH), PANEL)
                comp.paste(last_panel, (int(-PW * e), 0))
                comp.paste(pan, (int(PW * (1 - e)), 0))
                comp = comp.resize((max(1, PW // blur), PH), Image.BILINEAR).resize((PW, PH), Image.BILINEAR)
                pan_show, geo_show = comp, None
            else:
                pan_show, geo_show = pan, geo
            img.paste(rounded(pan_show), (PX, PY), rounded(pan_show))
            d.rounded_rectangle((PX, PY, PX + PW, PY + PH), radius=26, outline=DIM, width=3)
            if sh.over and geo_show is not None:
                sh.over(img, d, t, geo_show)
            elif sh.over and not sh.take:
                sh.over(img, d, t, None)
            last_panel = pan
        if stills is not None:
            img.save(OUT / f"_v2_still_{t:g}.png")
        else:
            enc.stdin.write(img.tobytes())
    for r in readers.values():
        for x in (r if isinstance(r, tuple) else (r,)):
            x.close()
    if enc:
        enc.stdin.close()
        enc.wait()


# ---------------------------------------------------------------- SFX
SR = 48000


def _env(n, a=0.005, r=0.1):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)


def sfx_bank() -> dict:
    rng = np.random.default_rng(7)

    def whoosh(d=0.32):
        n = int(SR * d)
        noise = rng.standard_normal(n)
        t = np.linspace(0, 1, n)
        # band sweep: moving average with shrinking window = rising brightness
        out = np.zeros(n)
        k = np.convolve(noise, np.ones(6) / 6, "same")
        out = k * np.sin(np.pi * t) ** 2
        return 0.35 * out
    def pop():
        n = int(SR * 0.09); t = np.arange(n) / SR
        return 0.5 * np.sin(2 * np.pi * (900 - 4000 * t) * t) * _env(n, 0.002, 0.025)
    def ding():
        n = int(SR * 0.9); t = np.arange(n) / SR
        return 0.28 * (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1975.5 * t)) * _env(n, 0.003, 0.28)
    def buzz():
        n = int(SR * 0.32); t = np.arange(n) / SR
        return 0.22 * np.sign(np.sin(2 * np.pi * 98 * t)) * _env(n, 0.004, 0.16) + 0.15 * np.sin(2 * np.pi * 73 * t) * _env(n, 0.004, 0.2)
    def click():
        n = int(SR * 0.018)
        return 0.18 * rng.standard_normal(n) * _env(n, 0.0005, 0.004)
    def riser(d=0.6):
        n = int(SR * d); t = np.arange(n) / SR
        f = 300 + 1500 * (t / d) ** 2
        return 0.18 * (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + 0.5 * rng.standard_normal(n) * 0.3) * (t / d) ** 2
    def impact():
        n = int(SR * 0.6); t = np.arange(n) / SR
        return 0.55 * np.sin(2 * np.pi * (70 * np.exp(-t * 4)) * t * 2) * _env(n, 0.002, 0.18) + 0.08 * rng.standard_normal(n) * _env(n, 0.001, 0.03)
    return {"whoosh": whoosh(), "pop": pop(), "ding": ding(), "buzz": buzz(), "click": click(), "riser": riser(),
            "impact": impact()}


def sfx_events(shots: list[Shot]) -> list[tuple[float, str]]:
    ev = [(B_DONE_V, "ding"), (A_FAIL_V, "buzz"), (6.45 - 0.6, "riser"), (W_at("one", 7.5), "impact"),
          (W_at("Claude", 8.3), "impact"), (16.56, "buzz"), (19.55, "pop"), (22.35, "pop"), (W_at("four", 23.0), "pop"),
          (W_at("three", 30.0), "ding"), (W_at("Put", 34.0), "pop"), (W_at("build", 35.5), "pop"),
          (W_at("mistakes", 37.0), "pop"), (42.10, "ding"), (44.30, "impact"), (TOTAL - 0.30, "whoosh")]
    ev += [(s.t0 - 0.08, "whoosh") for s in shots if s.whip]
    ev += [(10.10 - 0.08, "whoosh")]
    # key clicks while the CLAUDE.md line types (take D 1.4 -> 5.9 s shown over 24.9 -> 27.9 s; ~57 keys)
    ev += [(24.9 + 3.0 * i / 57, "click") for i in range(0, 57, 2)]
    ev += [(38.95 + 0.25 + 0.12 * i, "click") for i in range(5)]
    return ev


def write_sfx(shots) -> Path:
    bank = sfx_bank()
    buf = np.zeros(int(SR * (TOTAL + 1)))
    for t, name in sfx_events(shots):
        s = bank[name]
        i = int(t * SR)
        buf[i:i + len(s)] += s[: len(buf) - i]
    st = np.stack([buf, buf], 1)
    st = np.clip(st * 32767 * 0.8, -32767, 32767).astype(np.int16)
    p = OUT / "_v2_sfx.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    return p


# ---------------------------------------------------------------- captions
KEY = {"claude.md", "22", "six", "two", "three", "offline", "/init", "pytest", "one", "four"}


def tokens() -> list[list]:
    ws = [list(w) for w in WORDS]
    out, i = [], 0
    while i < len(ws):
        a = [w[0].strip(",.?").lower() for w in ws[i:i + 4]]
        if a[:4] == ["claude", "dot", "m", "d"]:
            p = ws[i + 3][0][-1] if ws[i + 3][0][-1] in ".,:" else ""
            out.append(["CLAUDE.md" + p, ws[i][1], ws[i + 3][2]]); i += 4; continue
        if a[:2] == ["slash", "init"]:
            p = ws[i + 1][0][-1] if ws[i + 1][0][-1] in ".," else ""
            out.append(["/init" + p, ws[i][1], ws[i + 1][2]]); i += 2; continue
        w = ws[i]
        w[0] = {"timeout.": "time out.", "Office": "office", "difference,": "difference?"}.get(w[0], w[0])
        out.append(w); i += 1
    return out


def phrases():
    out, g = [], []
    ws = tokens()
    for i, w in enumerate(ws):
        g.append(w)
        if len(g) == 3 or w[0].endswith((".", ",", ":", "?")) or i == len(ws) - 1:
            out.append([g[0][1], g[-1][2], " ".join(x[0] for x in g).rstrip(",:")]); g = []
    m: list = []
    for s0, e0, t in out:
        if m and len(t.split()) == 1 and s0 - m[-1][1] < 0.4 and len(m[-1][2].split()) < 4:
            ps, _, pt = m.pop(); m.append([ps, e0, f"{pt} {t}"])
        else:
            m.append([s0, e0, t])
    fixed = []
    for i, (s, e, t) in enumerate(m):
        nxt = m[i + 1][0] if i + 1 < len(m) else e + 0.3
        t = t.replace("making or", "making. Or")
        fixed.append((s, max(e, min(nxt, e + 0.35)), t[0].upper() + t[1:] if i == 0 or m[i - 1][2].endswith((".", "?")) else t))
    return fixed


def ts(t: float, sep: str) -> str:
    h, r = divmod(t, 3600); mm, s = divmod(r, 60)
    return (f"{int(h):02d}:{int(mm):02d}:{s:06.3f}".replace(".", ",") if sep == ","
            else f"{int(h)}:{int(mm):02d}:{s:05.2f}")


def write_subs() -> Path:
    ph = phrases()
    (OUT / "cc60_claude_md_v2.en.srt").write_text(
        "".join(f"{i}\n{ts(s, ',')} --> {ts(e, ',')}\n{t}\n\n" for i, (s, e, t) in enumerate(ph, 1)))
    style = ("Style: Cap,DejaVu Sans,78,&H00FFFFFF,&H00FFFFFF,&H00201210,&H00000000,1,0,0,0,100,100,0,0,1,6,0,"
             f"8,60,60,{CAP_Y},1")
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
            "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
            "MarginV,Encoding\n" + style + "\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,"
            "Effect,Text\n")

    def colour(t: str) -> str:
        return " ".join(("{\\c&H3BD4FF&}" + w + "{\\c&HFFFFFF&}") if w.strip(".,:?").lower() in KEY else w
                        for w in t.split())
    p = OUT / "_v2_captions.ass"
    p.write_text(head + "".join(f"Dialogue: 0,{ts(s, '.')},{ts(e, '.')},Cap,,0,0,0,,"
                                f"{{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}}{colour(t)}\n" for s, e, t in ph))
    return p


def mux(sfx: Path, ass: Path) -> Path:
    out = OUT / "cc60_claude_md_v2.mp4"
    fc = (f"[0:v]subtitles={ass}[v];"
          f"[2:a]atrim=39.5:{39.5 + TOTAL},asetpts=PTS-STARTPTS,volume=-17dB,afade=t=in:d=0.4,"
          f"afade=t=out:st={TOTAL - 1.2}:d=1.2[mus];"
          "[1:a]asplit=2[nar][sc];"
          "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[duck];"
          "[nar][duck][3:a]amix=inputs=3:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "_v2_video.mp4"), "-i", str(AUD / "narration.wav"),
                    "-i", str(AUD / "music_bed.mp3"), "-i", str(sfx), "-filter_complex", fc, "-map", "[v]",
                    "-map", "[a]", "-t", f"{TOTAL:.2f}", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    str(out)], check=True)
    return out


def main() -> None:
    OUT.mkdir(exist_ok=True)
    if "--still" in sys.argv:
        render([float(a) for a in sys.argv[sys.argv.index("--still") + 1:]])
        return
    if "--mux-only" not in sys.argv:
        render()
    out = mux(write_sfx(build_shots()), write_subs())
    print(out)


if __name__ == "__main__":
    main()
