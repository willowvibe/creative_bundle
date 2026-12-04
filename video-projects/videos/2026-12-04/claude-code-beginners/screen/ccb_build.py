"""Claude Code for beginners: timeline (build) + scene types, on the EP3/UPI renderer (render_scenes.py).

Footage = the real Claude Code TUI take (../rec/ccb_take.mkv; trust dialog from ../rec/discarded/take0_auto_mode.mkv).
The take's terminal was larger than the 1920x1080 capture, so the bottom rows (permission menus, mode line, input box)
are cut off. Where a beat needs them, a labelled card shows the real screen text captured from tmux at that moment
("screen text"), never invented. Rehearsal beat: real outputs from ../runs/rehearsal (claude -p logs).
"""
from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

R = sys.modules["__main__"] if hasattr(sys.modules["__main__"], "Code") else __import__("render_scenes")
HERE = Path(__file__).resolve().parent
TAKE = HERE.parent / "rec/ccb_take.mkv"
TAKE0 = HERE.parent / "rec/discarded/take0_auto_mode.mkv"
W, H, FPS = 1920, 1080, 30
FB = "/usr/share/fonts/opentype/fira/FiraSans-Bold.otf"
FR = "/usr/share/fonts/opentype/fira/FiraSans-Regular.otf"
FM = "/usr/share/fonts/opentype/fira/FiraMono-Regular.otf"
FMB = "/usr/share/fonts/opentype/fira/FiraMono-Bold.otf"
BG, INK = (14, 18, 32), (14, 18, 32)
COL = {"yellow": (255, 212, 59), "green": (126, 231, 135), "red": (255, 107, 107), "white": (240, 242, 248),
       "dim": (150, 158, 185), "blue": (98, 196, 255), "pink": (255, 121, 198)}
_F: dict = {}


def f(path, size):
    if (path, size) not in _F:
        _F[(path, size)] = ImageFont.truetype(path, size)
    return _F[(path, size)]


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- footage
class _Reader:
    """Sequential frames of one clip (src_t0..src_t1) played at `speed`, via one ffmpeg pipe."""

    def __init__(self, path, src_t0, src_t1, speed):
        self.args = (str(path), src_t0, src_t1, speed)
        self.p = None
        self.n = -1
        self.last = None

    def frame(self, k):  # k = output frame index from the clip start
        if self.p is None or k < self.n:
            self._open()
        while self.n < k:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break  # clip ended: hold the last frame
            self.last = buf
            self.n += 1
        return Image.frombytes("RGB", (W, H), self.last) if self.last else Image.new("RGB", (W, H), BG)

    def _open(self):
        path, a, b, sp = self.args
        if self.p:
            self.p.kill()
        self.p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", path,
                                   "-vf", f"setpts=PTS/{sp:.5f},fps={FPS},scale={W}:{H}", "-f", "rawvideo",
                                   "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.n = -1
        self.last = None


@dataclass
class Footage:
    """Clips: (narr_t0, narr_t1, src_t0, src_t1[, path]). Each clip is time-stretched to fill its narration span.
    cards: (t0, t1, title, lines, pick_index|None, label) — real screen text the recording cut off.
    notes: (t0, t1, text, color) — callout pills top-left."""
    title: str
    clips: list
    cards: list = field(default_factory=list)
    notes: list = field(default_factory=list)

    def __post_init__(self):
        self.readers = []
        for c in self.clips:
            n0, n1, s0, s1 = c[:4]
            path = c[4] if len(c) > 4 else TAKE
            sp = max(0.05, (s1 - s0) / max(0.1, n1 - n0))
            self.readers.append((n0, n1, sp, _Reader(path, s0, s1, sp)))

    def draw(self, t):
        rd = None
        for n0, n1, sp, r in self.readers:
            if n0 <= t:
                rd = (n0, n1, sp, r)
        n0, n1, sp, r = rd or self.readers[0]
        im = r.frame(max(0, int(round((t - n0) * FPS)))).copy()
        d = ImageDraw.Draw(im, "RGBA")
        if sp > 1.4 and t < n1:
            txt = f"{sp:.0f}× speed" if sp >= 3 else f"{sp:.1f}× speed"
            tw = d.textlength(txt, font=f(FB, 28)) + 36
            d.rounded_rectangle((1860 - tw, 186, 1860, 232), 23, fill=(0, 0, 0, 200))
            d.text((1860 - tw + 18, 192), txt, font=f(FB, 28), fill=COL["yellow"])
        for note in self.notes:
            nt0, nt1, text, col = note[:4]
            ny = note[4] if len(note) > 4 else 905
            if nt0 <= t < nt1:
                a = int(255 * ease((t - nt0) / 0.35) * (1 - ease((t - (nt1 - 0.35)) / 0.35)))
                w = d.textlength(text, font=f(FB, 36)) + 60
                d.rectangle((0, ny - 20, 1480, ny + 90), fill=(10, 12, 22, int(a * 0.88)))
                d.rounded_rectangle((60, ny, 60 + w, ny + 70), 35, fill=INK + (int(a * 0.95),), outline=COL[col] + (a,), width=3)
                d.text((90, ny + 13), text, font=f(FB, 36), fill=COL[col] + (a,))
        for ct0, ct1, title, lines, pick, label in self.cards:
            if ct0 <= t < ct1:
                self._card(d, t, ct0, ct1, title, lines, pick, label)
        return im

    def _card(self, d, t, t0, t1, title, lines, pick, label):
        a = int(255 * ease((t - t0) / 0.3) * (1 - ease((t - (t1 - 0.3)) / 0.3)))
        x0, w = 60, 1340
        lh = 52
        h = 110 + lh * len(lines) + 56
        y0 = 1040 - h
        d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 22, fill=(22, 24, 38, a), outline=COL["blue"] + (a,), width=3)
        d.text((x0 + 36, y0 + 30), title, font=f(FB, 40), fill=COL["white"] + (a,))
        for i, s in enumerate(lines):
            y = y0 + 100 + i * lh
            on = pick is not None and i == pick and t > t0 + 0.9
            if on:
                d.rounded_rectangle((x0 + 24, y - 6, x0 + w - 24, y + lh - 10), 10, fill=COL["blue"] + (int(a * 0.25),))
            d.text((x0 + 40, y), ("> " if on else "  ") + s, font=f(FMB if on else FM, 32),
                   fill=(COL["white"] if on else COL["dim"]) + (a,))
        d.text((x0 + 36, y0 + h - 44), label, font=f(FR, 24), fill=COL["dim"] + (int(a * 0.85),))


# ---------------------------------------------------------------- terminal cards
@dataclass
class TermCard:
    """One or two terminal panels of real output lines. panels: (t_in, header, lines, marks) where marks are
    (t, line_index, kind: 'strike'|'good'|'hl', note)."""
    title: str
    panels: list
    sub: str = ""
    image: tuple = ()  # (t_in, path, box)

    def draw(self, t):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im, "RGBA")
        d.text((80, 70), self.title, font=f(FB, 52), fill=COL["white"])
        if self.sub:
            d.text((80, 138), self.sub, font=f(FR, 28), fill=COL["dim"])
        n = len(self.panels)
        pw = (W - 160 - 40 * (n - 1)) // n if not self.image else 1000
        for k, (tin, header, lines, marks) in enumerate(self.panels):
            if t < tin:
                continue
            a = int(255 * ease((t - tin) / 0.4))
            x0, y0 = 80 + k * (pw + 40), 200
            h = 90 + 46 * len(lines)
            d.rounded_rectangle((x0, y0, x0 + pw, y0 + h), 18, fill=(30, 30, 46, a))
            d.text((x0 + 28, y0 + 22), header, font=f(FB, 30), fill=COL["yellow"] + (a,))
            for i, s in enumerate(lines):
                y = y0 + 76 + i * 46
                d.text((x0 + 28, y), s, font=f(FM, 28), fill=(230, 230, 230, a))
                for mt, li, kind, note in marks:
                    if li != i or t < mt:
                        continue
                    u = ease((t - mt) / 0.4)
                    tw = d.textlength(s, font=f(FM, 28))
                    if kind == "strike":
                        d.line((x0 + 28, y + 17, x0 + 28 + tw * u, y + 17), fill=COL["red"], width=4)
                    elif kind in ("good", "hl"):
                        d.rounded_rectangle((x0 + 18, y - 4, x0 + 38 + tw, y + 38), 8, outline=COL["green" if kind == "good" else "yellow"], width=3)
                    if note:
                        d.text((x0 + 28, y0 + h + 18), note, font=f(FB, 30), fill=COL["red" if kind == "strike" else "green"])
        if self.image and t >= self.image[0]:
            img = Image.open(self.image[1]).convert("RGB")
            bx = self.image[2]
            img.thumbnail((bx[2] - bx[0], bx[3] - bx[1]))
            im.paste(img, (bx[0], bx[1]))
        return im


def build(words, outputs):
    from diagram import Caption, Diagram, Edge, Node
    toks = [R.norm(w[0]) for w in words]

    def A(phrase, after=0.0, off=0.0):
        """Start time of the first occurrence of `phrase` that starts at or after `after` (order-free)."""
        want = [R.norm(x) for x in phrase.split()]
        for i in range(len(toks) - len(want) + 1):
            if words[i][1] >= after and toks[i:i + len(want)] == want:
                return words[i][1] + off
        raise KeyError(f"cue not found after {after}: {phrase!r}")
    sc = []

    # 1 hook: the finished tool running (real terminal, end of the take)
    t_cost = A("it cost about")
    sc.append((0.0, Footage("hook", [(0.0, 11.9, 1009.0, 1024.5)],
                            notes=[(A("i typed 4 prompts", 0) if False else 8.4, 11.6, "4 prompts · 32 tests · ≈ $0.41", "yellow")])))

    # 2 problem: the chat copy-paste loop
    p0 = A("if you've used chatgpt")
    ask, copy, runit, breaks, paste = A("you ask"), A("you copy it"), A("you run it"), A("it breaks"), A("you paste the error")
    cx, cy, r = 960, 560, 300
    pos = [(cx, cy - r), (cx + r * 1.15, cy - 40), (cx + r * 0.75, cy + r * 0.9), (cx - r * 0.75, cy + r * 0.9), (cx - r * 1.15, cy - 40)]
    names = [("ask", "you ask", "message-square", ask), ("code", "it gives code", "code-xml", ask + 0.8),
             ("copy", "copy into a file", "file-code-2", copy), ("run", "run it → it breaks", "terminal", runit),
             ("paste", "paste the error back", "x", paste)]
    nodes = {k: Node(x, y, lab, tt, icon=ic, color="pink" if k in ("run", "paste") else "purple", w=330, h=170)
             for (k, lab, ic, tt), (x, y) in zip(names, pos)}
    keys = [n[0] for n in names]
    edges = [Edge(keys[i], keys[(i + 1) % 5], names[(i + 1) % 5][3], "pink") for i in range(5)]
    sc.append((p0, Diagram(nodes, edges, [Caption(A("round you go"), 960, 1000, "…and round you go", 40, "pink")],
                           title=(p0, "Coding with a chat AI"))))

    # 3 Claude Code is different
    d0 = A("claude code is different")
    term, files, create, cmds, see, asks = (A("it runs in your terminal"), A("can read your files"), A("create new ones"),
                                            A("run commands"), A("see what happened"), A("it asks you"))
    sc.append((d0, Diagram({
        "cc": Node(960, 480, "Claude Code", d0, icon="terminal", sub="your terminal · your folder", color="yellow", w=420, h=200,
                   states=[(asks, "flash")]),
        "r": Node(330, 250, "read files", files, icon="search", color="cyan", w=300, h=150),
        "c": Node(330, 640, "create files", create, icon="file-code-2", color="cyan", w=300, h=150),
        "x": Node(1590, 250, "run commands", cmds, icon="code-xml", color="cyan", w=300, h=150),
        "s": Node(1450, 640, "see results", see, icon="check", color="green", w=300, h=150),
    }, [Edge("cc", "r", files, "cyan"), Edge("cc", "c", create, "cyan"), Edge("cc", "x", cmds, "cyan"), Edge("cc", "s", see, "green")],
        [Caption(asks, 960, 980, "…and it asks before it changes anything", 40, "white")],
        title=(d0, "Claude Code works inside your project"))))

    # 4 the project: real output + chart from the take, then the folder
    pj = A("here's our project")
    final_lines = ["$ uv run upi_report.py 2026-10", "UPI — October 2026",
                   "                       value  vs Sep 26  vs Oct 25",
                   "Payments (crore)     2,546.67    +5.81%    +23.02%",
                   "Money (₹ crore)  31,52,929.46    +7.34%    +15.59%",
                   "Avg payment (₹)      1,238.06    +1.44%     -6.04%"]
    sc.append((pj, TermCard("The project: a UPI report tool", [(pj + 1.0, "terminal", final_lines, [])],
                            sub="built with Claude Code from the UPI data of the last video",
                            image=(A("and it prints"), str(HERE.parent / "rec/final_report_2026-10.png"), (1000, 200, 1840, 640)))))
    fold = A("our folder has just one file")
    sc.append((fold, TermCard("Where we start", [(fold, "upi-report/", ["upi-report/", "└── data/", "    └── upi_monthly.csv   (128 months, NPCI)"], [])],
                              sub="one CSV, nothing else")))

    # 5 setup: trust dialog (take0), then launch + manual mode
    st = A("to start open")
    mode = A("you also see the mode")
    sc.append((st, Footage("setup", [(st, mode, 0.0, 9.5, TAKE0), (mode, A("step 1."), 1.5, 14.0)],
                           notes=[(st + 4.3, mode - 0.2, "you just type: claude  (extra flags are only for this recording)", "yellow")],
                           cards=[(mode + 0.3, A("step 1.") - 0.2, "The mode line (bottom of the screen)",
                                   ["manual mode on · ? for shortcuts", "accept edits on", "plan mode on"], 0,
                                   "screen text · this row is cut off in the recording")])))

    # 6 /init + CLAUDE.md
    s1 = A("step 1.")
    asks1 = A("it asks, do you want to create")
    note1 = A("this file is like a note")
    knows = A("it already knows")
    rules = A("now add your own rules")
    restart = A("then restart claude")
    sc.append((s1, Footage("init", [(s1, asks1, 14.0, 25.0), (asks1, note1, 25.0, 37.5), (note1, rules, 38.0, 57.0),
                                    (rules, restart, 83.0, 101.0), (restart, A("step 2"), 104.0, 109.0)],
                           cards=[(asks1 + 0.2, note1 - 0.1, "Do you want to create CLAUDE.md?",
                                   ["1. Yes", "2. Yes, and switch to accept edits", "3. No"], 0,
                                   "screen text · the menu is cut off in the recording")],
                           notes=[(knows, knows + 4.5, "columns · units · first 3 months are zeros", "green", 250)])))

    # 7 plan mode
    s2 = A("step 2")
    look = A("in plan mode")
    desc = A("now i describe")
    plan = A("and here's the plan")
    readp = A("readtheplan")
    change = A("i want the chart")
    tell = A("tell claude what to change")
    approve = A("it updates the plan")
    prompt_lines = ["I want a small command-line tool called upi_report.py.", "I run it with a month, like:",
                    "  uv run upi_report.py 2026-10", "Print payments, money moved, average payment,",
                    "and the change vs last month and last year.", "Save a chart with my month highlighted.",
                    "Plan it first; don't write code yet."]
    sc.append((s2, Footage("plan", [(s2, desc, 109.5, 122.5), (desc, plan, 123.0, 150.0), (plan, A("it lists the edge"), 152.0, 160.0), (A("it lists the edge"), change, 183.0, 189.0),
                                    (change, approve, 189.0, 192.0), (approve, A("step 3"), 194.0, 221.0)],
                           cards=[(max(A("press shift and tab") + 0.6, s2 + 4.2), look + 1.0, "Shift+Tab cycles the mode",
                                   ["manual mode on", "accept edits on", "plan mode on"], 2,
                                   "screen text · mode line cut off in the recording"),
                                  (desc + 0.2, plan - 0.2, "My prompt (typed in plan mode)", prompt_lines, None,
                                   "the exact prompt · input box cut off in the recording"),
                                  (change, tell + 2.0, "Would you like to proceed?",
                                   ["1. Yes, and use auto mode", "2. Yes, manually approve edits", "3. Tell Claude what to change"], 2,
                                   "screen text · the menu is cut off in the recording"),
                                  (A("one line."), approve + 1.3, "My change",
                                   ["One change: the chart should show only", "the last 24 months, not the full history."], None,
                                   "the exact text typed"),
                                  (approve + 1.4, A("step 3") - 0.2, "Would you like to proceed?",
                                   ["1. Yes, and use auto mode", "2. Yes, manually approve edits", "3. Tell Claude what to change"], 1,
                                   "screen text · the menu is cut off in the recording")],
                           notes=[(A("it read my rules"), A("it lists the edge") - 0.1, "crore · ₹ · Indian commas: from CLAUDE.md", "green")])))

    # 8 build
    s3 = A("step 3")
    create_f, run_f, oct_, awk, broke, guess = (A("first, it asks to create"), A("then it asks to run"), A("it runs the tool for"),
                                                A("then it tries the awkward"), A("one of those broke"), A("it even noticed"))
    s4 = A("step 4")
    sc.append((s3, Footage("build", [(s3, create_f, 222.0, 241.0), (create_f, run_f, 241.0, 249.0), (run_f, oct_, 249.0, 257.0),
                                     (oct_, awk, 257.0, 263.5), (awk, broke, 263.5, 338.0), (broke, guess, 338.0, 353.0),
                                     (guess, s4, 848.0, 870.0)],
                           cards=[(max(create_f + 0.3, s3 + 4.2), run_f + 1.2, "Do you want to create upi_report.py?", ["1. Yes"], 0,
                                   "screen text · the menu is cut off in the recording")],
                           notes=[(broke + 0.3, guess - 0.2, "2016-05 crashed the chart → Claude fixed it", "red"),
                                  (guess + 1.0, s4 - 0.3, "plan guessed ₹1,238.04 · real ₹1,238.06", "yellow")])))

    # 9 tests
    green = A("green tests are proof")
    sc.append((s4, Footage("tests", [(s4, A("the calculations, the indian"), 911.0, 931.0), (A("the calculations, the indian"), A("this is the important"), 931.0, 950.0),
                                     (A("this is the important"), A("now here's something"), 1019.3, 1025.0)],
                           cards=[(s4 + 4.2, A("the calculations, the indian") + 1.0, "My prompt",
                                   ["Now add tests with pytest for the calculations", "and the error cases, and run them."], None,
                                   "the exact text typed")],
                           notes=[(A("this is the important") + 0.3, green + 2.0, "32 passed", "green")])))

    # 10 practice run: same prompts, different result (rehearsal logs)
    pr = A("now here's something")
    us = A("with american commas")
    ind = A("in india we write")
    fixp = A("one prompt fixed it")
    before = ["Payments (crore)          2,546.67   +5.8%  +23.0%",
              "Money moved (Rs crore) 3,152,929.46  +7.3%  +15.6%",
              "Average payment (Rs)      1,238.06   +1.4%   -6.0%"]
    after = ["Payments (crore)          2,546.67   +5.8%  +23.0%",
             "Money moved (₹ crore)  31,52,929.46  +7.3%  +15.6%",
             "Average payment (₹)       1,238.06   +1.4%   -6.0%"]
    sc.append((pr, TermCard("Practice run: same prompts, different result",
                            [(A("same data, same rules"), "practice run · first output", before,
                              [(us - 1.0, 1, "strike", "American commas — nothing crashed, no test failed")]),
                             (fixp, "after one prompt", after, [(fixp + 0.5, 1, "good", "31,52,929.46 · Indian commas, ₹")])],
                            sub="real output from the rehearsal run (claude -p logs)")))

    # 11 finished tool
    fin = A("here's the finished tool")
    chk = A("i checked every number")
    sc.append((fin, Footage("finish", [(fin, A("so, what did it cost"), 1009.0, 1017.0)],
                            notes=[(A("up almost 6"), A("and the average payment", fin), "+5.81% vs Sep · +23.02% vs Oct 2025", "green"),
                                   (A("and the average payment", fin), chk, "average payment −6.04%", "yellow"),
                                   (chk, A("so, what did it cost"), "all match my own calculation", "green")])))

    # 12 cost + habits
    cost = A("so, what did it cost")
    habits = A("four habits")
    sc.append((cost, R.Recap([
        (A("four prompts"), "4 prompts", "/init · plan · one change · tests"),
        (A("under three minutes"), "≈ 2 min", "of Claude working (its own timers)"),
        (A("about 40 cents", cost), "≈ $0.41", "as Claude Code reports it"),
    ], (A("your numbers will differ"), "Your numbers will differ."), title="What it cost")))
    sc.append((habits, R.Recap([
        (A("give claude a"), "CLAUDE.md", "your rules, read every session"),
        (A("plan before it codes"), "Plan mode", "change your mind before code"),
        (A("make it write tests"), "Tests", "green tests are proof"),
        (A("and read what it made"), "Read it", "every time"),
    ], (A("next week"), "Next: Polars vs pandas vs DuckDB"), title="4 habits")))

    R.OVERLAY["sections"] = [
        (0.15, "CLAUDE CODE", "for beginners", False),
        (pj, "THE PROJECT", "a UPI report tool", False),
        (st, "SETUP", "open your folder, type claude", False),
        (s1, "STEP 1", "CLAUDE.md", False),
        (s2, "STEP 2", "Plan before code", False),
        (s3, "STEP 3", "It builds", False),
        (s4, "STEP 4", "Tests", False),
        (pr, "THE CATCH", "same prompt, different result", False),
        (fin, "RESULT", "the finished tool", False),
        (cost, "COST", "as Claude Code reports it", False),
        (habits, "4 HABITS", "to take away", False),
    ]
    R.OVERLAY["callouts"] = []
    return sc
