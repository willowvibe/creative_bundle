"""UPI long's timeline: build() plus two scene types (LineChart, Bars). Imported by render_scenes.py (EP3's renderer).

Every number drawn here comes from ../demo/data/upi_monthly.csv (NPCI, pulled 2026-12-04) or outputs.json.
The bottom-right corner (x > 1480, y > 700) stays free for the avatar.
"""
from __future__ import annotations

import calendar
import csv
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

R = sys.modules["__main__"] if hasattr(sys.modules["__main__"], "Code") else __import__("render_scenes")  # share OVERLAY, Code, Web, Cues
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "demo/data/upi_monthly.csv"
FB = "/usr/share/fonts/opentype/fira/FiraSans-Bold.otf"
FR = "/usr/share/fonts/opentype/fira/FiraSans-Regular.otf"
FM = "/usr/share/fonts/opentype/fira/FiraMono-Medium.otf"
BG, GRID, AXIS = (14, 18, 32), (36, 42, 64), (120, 128, 156)
COL = {"line": (98, 196, 255), "yellow": (255, 212, 59), "red": (255, 107, 107), "green": (126, 231, 135),
       "white": (240, 242, 248), "dim": (130, 138, 165), "pink": (255, 121, 198)}
_F: dict = {}


def f(path: str, size: int) -> ImageFont.FreeTypeFont:
    if (path, size) not in _F:
        _F[(path, size)] = ImageFont.truetype(path, size)
    return _F[(path, size)]


def load() -> list[tuple[str, float]]:
    with open(DATA) as fh:
        return [(r["month"], float(r["volume_mn"]) / 10) for r in csv.DictReader(fh)]


def pill(d: ImageDraw.ImageDraw, x: float, y: float, text: str, col: tuple, size: int, a: int, anchor="mm") -> None:
    fo = f(FB, size)
    w = d.textlength(text, font=fo) + size * 1.2
    h = size * 1.75
    x0 = x - w / 2 if anchor == "mm" else x
    d.rounded_rectangle((x0, y - h / 2, x0 + w, y + h / 2), h / 2, fill=BG + (int(a * 0.92),), outline=col + (a,), width=3)
    d.text((x0 + w / 2, y), text, font=fo, fill=col + (a,), anchor="mm")


@dataclass
class LineChart:
    """Monthly UPI payments (crore) from `start`, drawn in from t0 over `dur`.
    marks: (t, month, text, color) dot + label on a point; febs: time the February points turn red;
    notes: (t, x, y, text, color, size[, until]) pills."""
    title: str
    t0: float
    dur: float = 3.0
    start: str = "2019-01"
    marks: list = field(default_factory=list)
    febs: float | None = None
    notes: list = field(default_factory=list)

    def __post_init__(self) -> None:
        self.pts = [(m, v) for m, v in load() if m >= self.start]
        self.vmax = 2800.0

    def xy(self, i: int, v: float) -> tuple[float, float]:
        x0, x1, y0, y1 = 190, 1440, 240, 810
        return x0 + (x1 - x0) * i / (len(self.pts) - 1), y1 - (y1 - y0) * v / self.vmax

    def draw(self, t: float) -> Image.Image:
        im = Image.new("RGB", (R.W, R.H), BG)
        d = ImageDraw.Draw(im, "RGBA")
        d.text((190, 110), self.title, font=f(FB, 50), fill=COL["white"])
        d.text((190, 172), "Source: NPCI UPI Product Statistics · monthly · pulled 4 Dec 2026", font=f(FR, 24),
               fill=COL["dim"])
        for v in range(0, 2801, 500):
            _, y = self.xy(0, v)
            d.line((190, y, 1440, y), fill=GRID, width=1)
            d.text((175, y), f"{v:,}", font=f(FR, 22), fill=AXIS, anchor="rm")
        for i, (m, _) in enumerate(self.pts):
            if m.endswith("-01"):
                x, _ = self.xy(i, 0)
                d.text((x, 830), m[:4], font=f(FR, 22), fill=AXIS, anchor="mt")
        u = R.ease((t - self.t0) / self.dur)
        n = max(2, int(u * (len(self.pts) - 1)) + 1)
        line = [self.xy(i, v) for i, (_, v) in enumerate(self.pts[:n])]
        d.line(line, fill=COL["line"], width=5, joint="curve")
        if self.febs is not None and t >= self.febs:
            a = int(255 * R.ease((t - self.febs) / 0.5))
            for i, (m, v) in enumerate(self.pts[:n]):
                if m.endswith("-02"):
                    x, y = self.xy(i, v)
                    d.ellipse((x - 11, y - 11, x + 11, y + 11), outline=COL["red"] + (a,), width=4)
            d.ellipse((1180, 246, 1202, 268), outline=COL["red"] + (a,), width=4)
            d.text((1440, 240), "every February", font=f(FB, 30), fill=COL["red"] + (a,), anchor="ra")
        for mt, month, text, col in self.marks:
            if t < mt:
                continue
            i = next(k for k, (m, _) in enumerate(self.pts) if m == month)
            x, y = self.xy(i, self.pts[i][1])
            a = int(255 * R.ease((t - mt) / 0.4))
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=COL[col] + (a,))
            pill(d, x - 230, y - 6, text, COL[col], 32, a)
        for note in self.notes:
            nt, x, y, text, col, size = note[:6]
            until = note[6] if len(note) > 6 else 1e9
            if nt <= t < until:
                pill(d, x, y, text, COL[col], size, int(255 * R.ease((t - nt) / 0.4)))
        return im


@dataclass
class Bars:
    """Vertical bars that grow in on their cue. items: (t, label, value, color, value_text).
    captions: (t, y, text, color, size[, until])."""
    title: str
    items: list
    vmax: float
    unit: str = ""
    captions: list = field(default_factory=list)
    groups: list = field(default_factory=list)  # (t, x0, x1, text, color): bracket label under a group of bars

    def draw(self, t: float) -> Image.Image:
        im = Image.new("RGB", (R.W, R.H), BG)
        d = ImageDraw.Draw(im, "RGBA")
        d.text((190, 110), self.title, font=f(FB, 50), fill=COL["white"])
        if self.unit:
            d.text((190, 172), self.unit, font=f(FR, 26), fill=COL["dim"])
        base, top = 780, 300
        n = len(self.items)
        gap, x0, x1 = 40, 200, 1400
        bw = (x1 - x0 - gap * (n - 1)) / n
        d.line((x0 - 20, base, x1 + 20, base), fill=AXIS, width=2)
        for i, (bt, label, v, col, vt) in enumerate(self.items):
            if t < bt:
                continue
            u = R.ease((t - bt) / 0.6)
            bx = x0 + i * (bw + gap)
            h = (base - top) * v / self.vmax * u
            d.rounded_rectangle((bx, base - h, bx + bw, base), 10, fill=COL[col] + (230,))
            a = int(255 * min(1.0, (t - bt) / 0.4))
            d.text((bx + bw / 2, base - h - 16), vt, font=f(FB, 40), fill=COL["white"] + (a,), anchor="md")
            d.text((bx + bw / 2, base + 18), label, font=f(FR, 28), fill=COL["dim"] + (a,), anchor="mt")
        for gt, g0, g1, text, col in self.groups:
            if t < gt:
                continue
            a = int(255 * R.ease((t - gt) / 0.4))
            gx0, gx1 = x0 + g0 * (bw + gap), x0 + g1 * (bw + gap) - gap
            d.line((gx0, 880, gx1, 880), fill=COL[col] + (a,), width=4)
            d.text(((gx0 + gx1) / 2, 896), text, font=f(FB, 32), fill=COL[col] + (a,), anchor="mt")
        for cap in self.captions:
            ct, y, text, col, size = cap[:5]
            until = cap[5] if len(cap) > 5 else 1e9
            if ct <= t < until:
                a = int(255 * R.ease((t - ct) / 0.4))
                d.text((800, y), text, font=f(FB, size), fill=COL[col] + (a,), anchor="mm")
        return im


def build(words: list, outputs: dict) -> list:
    from diagram import Caption, Diagram, Edge, Node
    Code, Web, Cues = R.Code, R.Web, R.Cues
    q = Cues(words)
    sc: list = []
    P = "~/upi $ "

    def run(key, t_cmd, t_out, keep=None, prompt=True):
        return [("cmd", t_cmd, key), ("out", t_cmd, (key, max(0.8, t_out - t_cmd), keep, prompt))]

    # ---- hook: the chart, the record month, the shrinking payment
    one_month, avg, thirty = q.at("in one month"), q.at("the average payment"), q.at("30 lines")
    sc.append((0.0, LineChart("UPI payments per month (crore)", t0=0.2, dur=4.6,
                              marks=[(one_month - 0.6, "2026-10", "Oct 2026: 2,547 crore", "yellow")],
                              notes=[(avg, 760, 400, "average payment  ₹1,836 → ₹1,260", "green", 40),
                                     (thirty, 760, 490, "~30 lines of Python", "white", 34)])))

    # ---- problem: fake data vs real data
    most, fake, real = q.at("most first projects"), q.at("some fake"), q.at("real data instead")
    sc.append((most, Diagram({
        "fake": Node(560, 520, "made-up dataset", most, icon="receipt", sub="a fake sales sheet", color="pink", w=420,
                     states=[(real, "dim")]),
        "real": Node(1250, 520, "real data", real, icon="globe", sub="every UPI payment in India", color="green", w=420,
                     states=[(real + 0.4, "flash")]),
    }, [Edge("fake", "real", real, "green")],
        [Caption(fake + 0.8, 560, 760, "you learn code… nobody cares", 34, "pink", until=real),
         Caption(real + 0.6, 1250, 760, "counted by NPCI, published monthly", 34, "green")],
        title=(most, "Your first project needs real data"))))
    npci = q.at("every upi payment")
    sc.append((npci, Web("npci.org.in/product/upi/product-statistics", tab="UPI Product Statistics", keys=[
        (npci, "npci", 0, 1.16, 800), (npci + 1.0, "npci", 490, 1.16, 800)], move=1.8)))
    csvf = q.at("i copied")
    n128, apr, nov = q.at("128 months"), q.at("from april"), q.at("to november")
    row, banks, made, moved = q.at("every row has"), q.at("number of banks"), q.at("how many payments"), q.at("how much money")
    sc.append((csvf, Code("Terminal — ~/upi", outputs=outputs, editor_h=0, term_lines=16, term_size=30, prompt=P,
                          events=run("rows", csvf + 0.3, n128) + run("head", apr - 0.2, apr + 1.0)
                          + run("tail", nov, nov + 0.9))))

    # ---- step 1: read the file
    s1 = q.at("step 1")
    src = R.demo("upi.py")
    imp, dictr, text, floats = q.at("we import"), q.at("dictreader"), q.at("as text"), q.at("into floats")
    crore1, div10, both = q.at("1 crore"), q.at("divide by 10"), q.at("now payments")
    fn, ret, run1 = q.at("a function called"), q.at("returns a list"), q.at("let's run it")
    n128b = q.at("128 months")
    ev = [("show", s1, src[:14]), ("hl", imp, (1, 1, dictr)), ("hl", dictr, (6, 7, text)), ("hl", text, (8, 12, crore1)),
          ("hl", crore1, (10, 10, both + 2.0)), ("hl", fn, (4, 4, ret)), ("hl", ret, (13, 14, run1)),
          ("show", run1, src[:21]), ("hl", run1, (20, 21, n128b + 3.0))]
    ev += run("upi", run1 + 0.4, n128b, keep=lambda s: s.startswith("128"))
    sc.append((s1, Code("upi.py — Visual Studio Code", outputs=outputs, tab0="upi.py", editor_h=720, term_lines=4,
                        events=ev, prompt=P, font_size=24, lh=33)))

    # ---- step 2: three questions
    s2 = q.at("step 2")
    q1, x47 = q.at("question 1"), q.at("47 times")
    q2, maxk, oct26 = q.at("question 2"), q.at("max function"), q.at("october 2026")
    festive = q.at("festive season")
    q3 = q.at("question 3")
    ev = [("show", s2, src), ("hl", q1, (23, 26, q2)), ("hl", q2, (28, 30, q3)), ("hl", maxk, (29, 29, festive)),
          ("hl", q3, (16, 17, q3 + 5.0)), ("hl", q3 + 5.0, (32, 35, q3 + 12.0))]
    ev += [("cmd", q1 + 1.0, "upi"), ("out", q1 + 1.0, ("upi", x47 - q1 - 1.0, lambda s: s.startswith("128") or s.startswith("Growth"), False)),
           ("out", oct26, ("upi", 0.0, lambda s: s.startswith("Biggest"), False))]
    sc.append((s2, Code("upi.py — Visual Studio Code", outputs=outputs, tab0="upi.py", editor_h=800, term_lines=4,
                        events=ev, prompt=P, font_size=26, lh=37, first=16)))
    total, cancel, look = q.at("total money"), q.at("so the crores"), q.at("look at every")
    sc.append((total, Diagram({
        "rs": Node(380, 500, "money moved", total, icon="receipt", sub="₹ crore", color="yellow", w=380),
        "n": Node(960, 500, "payments", total + 0.6, icon="table-2", sub="crore", color="cyan", w=380),
        "each": Node(1540, 500, "₹ per payment", cancel + 0.8, icon="check", sub="crores cancel", color="green", w=380),
    }, [Edge("rs", "n", total + 0.6, "yellow", label="÷"), Edge("n", "each", cancel + 0.8, "green", label="=")],
        [Caption(cancel, 960, 760, "crore ÷ crore = plain rupees", 40, "white")],
        title=(total, "Average payment = money ÷ payments"))))
    nums = ["1836", "1,629,", "1548.", "1392.", "1286", "1260."]
    ts = [q.at(n) for n in nums]
    vals = [(1836, "Nov 2021"), (1629, "Nov 2022"), (1548, "Nov 2023"), (1392, "Nov 2024"), (1286, "Nov 2025"),
            (1260, "Nov 2026")]
    smaller, chai = q.at("each one is"), q.at("it's for chai")
    sc.append((look, Bars("Average UPI payment, every November", [
        (tt, lab, v, "green" if i == 0 else "line", f"₹{v:,}") for i, (tt, (v, lab)) in enumerate(zip(ts, vals))],
        vmax=2000, unit="rupees per payment · value ÷ count",
        captions=[(smaller, 960, "more payments, each one smaller", "yellow", 40, chai),
                  (chai, 960, "rent and bills → chai, autos, ₹10 things", "yellow", 40)])))

    # ---- step 3: one chart
    s3 = q.at("step 3")
    chart = R.demo("chart.py")
    lists, plot, title_, run3, there = q.at("two lists"), q.at("then plot"), q.at("title"), q.at("run it"), q.at("there it is")
    ev = [("show", s3, chart), ("hl", lists, (8, 13, plot)), ("hl", plot, (15, 17, title_)), ("hl", title_, (18, 20, run3))]
    ev += run("chart", run3, run3 + 1.2)
    sc.append((s3, Code("chart.py — Visual Studio Code", outputs=outputs, tab0="chart.py", editor_h=760, term_lines=4,
                        events=ev, prompt=P, font_size=24, lh=33)))
    sc.append((there, Web("~/upi/upi_chart.png", tab="upi_chart.png", keys=[(there, "upi_chart", 0, 1.22, 750)])))

    # ---- the catch: February
    close, feb, only28, divide = q.at("look closely"), q.at("always in february"), q.at("only 28"), q.at("divide by the number")
    sc.append((close, LineChart("UPI payments per month (crore), 2021–2026", t0=close - 10, dur=0.1, febs=feb, start="2021-01",
                                notes=[(only28, 760, 400, "February 2026: only 28 days", "red", 40)])))
    pd_src = R.demo("per_day.py")
    calm = q.at("calendar module")
    jan = q.at("january 2026,")
    ev = [("show", divide, pd_src), ("hl", calm, (1, 1, calm + 2.5)), ("hl", calm + 2.5, (8, 11, jan + 8))]
    ev += run("per_day", calm + 0.8, jan - 0.3)
    sc.append((divide, Code("per_day.py — Visual Studio Code", outputs=outputs, tab0="per_day.py", editor_h=520,
                            term_lines=8, events=ev, prompt=P, font_size=26, lh=37, term_size=26)))
    didnt, compare, real_dip, habit = q.at("didn't drop"), q.at("compare that"), q.at("that one is"), q.at("most useful habit")
    sc.append((didnt, Bars("Payments per day (crore)", [
        (didnt, "Jan 2026", 70.0, "line", "70.0"), (didnt + 0.3, "Feb 2026", 72.8, "green", "72.8"),
        (compare, "Oct 2024", 53.5, "line", "53.5"), (compare + 0.3, "Nov 2024", 51.6, "red", "51.6")],
        vmax=90, unit="total ÷ days in the month",
        groups=[(didnt + 0.6, 0, 2, "February went UP", "green"), (real_dip, 2, 4, "a real dip", "red")],
        captions=[(habit, 980, "check the calendar · the units · how it was counted", "yellow", 38)])))

    # ---- next step: pandas
    np_ = q.at("so far we've")
    know = q.at("now you know")
    here_pd = q.at("here's the same")
    sc.append((np_, Diagram({
        "py": Node(620, 520, "plain Python", np_, icon="code-xml", sub="lists · loops · functions", color="cyan", w=440),
        "pd": Node(1300, 520, "pandas", here_pd, icon="table-2", sub="what analysts use every day", color="yellow", w=440),
    }, [Edge("py", "pd", here_pd, "yellow")],
        [Caption(know, 620, 770, "now you know what's underneath", 34, "cyan")],
        title=(np_, "Next step: the same project in pandas"))))
    pds = R.demo("upi_pandas.py")
    rd, col, gro, big, every, same = (q.at("read the csv"), q.at("add a column"), q.at("growth,"), q.at("biggest month."),
                                      q.at("every november,"), q.at("same answers"))
    ev = [("show", rd - 0.5, pds), ("hl", rd, (6, 6, col)), ("hl", col, (7, 8, gro)), ("hl", gro, (10, 10, big)),
          ("hl", big, (11, 11, every)), ("hl", every, (12, 12, same))]
    ev += run("pandas", same - 1.2, same)
    sc.append((rd - 0.5, Code("upi_pandas.py — Visual Studio Code", outputs=outputs, tab0="upi_pandas.py",
                              editor_h=460, term_lines=12, events=ev, prompt=P, font_size=24, lh=33, term_size=24)))

    # ---- close: the path
    path = q.at("if you want to become")
    basics, got, proj, pdn, chartsn, sql = (q.at("python basics"), q.at("which you've got"), q.at("a real project"),
                                           q.at("then pandas"), q.at("then charts"), q.at("then sql"))
    desc, own = q.at("the csv file and"), q.at("try your own")
    sc.append((path, Diagram({
        "b": Node(250, 440, "Python basics", basics, icon="code-xml", color="cyan", w=300, h=190, states=[(got, "green")]),
        "p": Node(610, 440, "a real project", proj, icon="file-code-2", sub="like this one", color="yellow", w=300, h=190),
        "pd": Node(970, 440, "pandas", pdn, icon="table-2", color="purple", w=300, h=190),
        "c": Node(1330, 440, "charts", chartsn, icon="sparkles", color="pink", w=300, h=190),
        "s": Node(1690, 440, "SQL", sql, icon="database", color="green", w=300, h=190),
    }, [Edge("b", "p", proj, "yellow"), Edge("p", "pd", pdn, "purple"), Edge("pd", "c", chartsn, "pink"),
        Edge("c", "s", sql, "green")],
        [Caption(desc, 760, 700, "CSV + all the code: link in the description", 36, "white"),
         Caption(own, 760, 790, "Which month grew fastest?  When did UPI cross 1,000 crore?", 32, "yellow")],
        title=(path, "The data analyst path"))))

    R.OVERLAY["sections"] = [
        (0.15, "YOUR FIRST DATA PROJECT", "real UPI data", False),
        (most, "THE DATA", "real, not made-up", False),
        (s1, "STEP 1", "Read the file", False),
        (s2, "STEP 2", "Ask three questions", False),
        (s3, "STEP 3", "One chart", False),
        (close, "THE CATCH", "February lies", False),
        (np_, "NEXT STEP", "Same answers in pandas", False),
        (path, "WHAT NEXT", "The data analyst path", False),
    ]
    q2 = Cues(words)
    R.OVERLAY["callouts"] = [
        (q2.at("128 months", 0.6), "129 lines = 1 header + 128 months", 3.4, False),
        (q2.at("number of banks"), "month · banks · volume_mn · value_cr", 6.0, True),
        (q2.at("1 crore"), "1 crore = 10 million  →  ÷ 10", 4.0, False),
        (q2.at("47 times", 0.3), "Nov 2018 → Nov 2026: 47×", 3.4, False),
        (q2.at("max function"), "key=lambda m: m[\"payments\"]  →  biggest by payments", 3.6, True),
        (q2.at("october 2026"), "Oct 2026: 2,547 crore payments", 4.0, False),
    ]
    return sc
