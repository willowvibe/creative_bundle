"""Claude Code in 60s #1: CLAUDE.md. Screen-only Short built from the two real runs in demo/runs/.

uv run --with pillow python make_short.py   ->  out/cc60_claude_md.mp4 (1080x1920, 30 fps) + out/cc60_claude_md.en.srt
python make_short.py --still 21.5 37.9      ->  out/_still_21.5.png ... (layout checks, no encode)

Keyframes are drawn with PIL at event times (narration words in audio/words.json), joined with the ffmpeg concat
demuxer, then captions (ASS) are burned and the levelled narration is added. Terminal lines are the real commands and
outputs from demo/runs/*.jsonl, trimmed to fit (long paths shortened). No avatar on Shorts (owner, 2026-11-29).
The narration's last line ("Full Claude Code MCP tutorial, linked below") is cut: the MCP video is not public until
12 Dec, after this Short goes out on 2 Dec.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
WORDS = json.loads((HERE / "audio" / "words.json").read_text())
NARR = HERE / "audio" / "narration.wav"
AUDIO_END = 49.10   # cut before "Full Claude Code MCP tutorial..."
END_HOLD = 1.8
TOTAL = AUDIO_END + END_HOLD

W, H = 1080, 1920
NAVY, PANEL, YELLOW, BLUE, WHITE = "#0E1220", "#161B2E", "#FFD43B", "#4B8BBE", "#FFFFFF"
GREY, RED, GREEN, DIM = "#8A93B0", "#FF6B6B", "#5BD68A", "#3A4260"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
HEAD_H, MID_Y, MID_H = 400, 410, 1030      # headline 0-400, panel 410-1440
CAP_Y = 1480                                # captions; bottom ~300 px left for the Shorts UI


def F(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- drawing helpers
def base(small: str, big: str, sub: str = "", small_col: str = BLUE, big_col: str = YELLOW) -> Image.Image:
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.text((W // 2, 105), small, font=F(BOLD, 42), fill=small_col, anchor="mm")
    d.text((W // 2, 215), big, font=F(BOLD, 92), fill=big_col, anchor="mm")
    if sub:
        d.text((W // 2, 318), sub, font=F(SANS, 44), fill=WHITE, anchor="mm")
    return img


def panel(img: Image.Image, title: str = "", y: int = MID_Y, h: int = MID_H) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((36, y, W - 36, y + h), radius=28, fill=PANEL, outline=DIM, width=3)
    for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        d.ellipse((70 + i * 38, y + 28, 92 + i * 38, y + 50), fill=c)
    if title:
        d.text((W // 2, y + 39), title, font=F(MONO, 30), fill=GREY, anchor="mm")
    return d


def term(img: Image.Image, title: str, lines: list[tuple[str, str]], hl: set[int] = frozenset()) -> None:
    """lines: (text, colour). hl: indexes drawn on a highlight bar."""
    d = panel(img, title)
    f, fb, lh, x, y = F(MONO, 36), F(MONOB, 36), 54, 70, MID_Y + 100
    for i, (t, col) in enumerate(lines):
        if i in hl:
            d.rounded_rectangle((52, y - 8, W - 52, y + lh - 6), radius=10, fill="#2A2F12" if col == YELLOW else
                                "#3A1A1F" if col == RED else "#123222")
        bold = t.startswith(("●", ">")) or i in hl
        d.text((x, y), t, font=fb if bold else f, fill=col)
        y += lh


def badge(img: Image.Image, text: str, col: str, y: int) -> None:
    d = ImageDraw.Draw(img)
    f = F(BOLD, 58)
    w = d.textlength(text, font=f)
    d.rounded_rectangle((W // 2 - w / 2 - 36, y, W // 2 + w / 2 + 36, y + 96), radius=48, fill=NAVY, outline=col, width=5)
    d.text((W // 2, y + 48), text, font=f, fill=col, anchor="mm")


# ---------------------------------------------------------------- scenes (state -> frame)
def s_hook(lit: int) -> Image.Image:
    img = base("CLAUDE CODE IN 60s · #1", "Same prompt.", "one file made the difference")
    d = ImageDraw.Draw(img)
    cards = [
        ("✗  WITHOUT CLAUDE.md", RED, ["23.6 s", "4 tool calls", "2 tests failed first"]),
        ("✓  WITH CLAUDE.md", GREEN, ["7.7 s", "1 tool call", "3 passed, first try"]),
    ]
    for i, (title, col, rows) in enumerate(cards):
        y0 = MID_Y + 10 + i * 505
        on = lit > i
        d.rounded_rectangle((60, y0, W - 60, y0 + 470), radius=30, fill=PANEL, outline=col if on else DIM, width=6)
        d.text((W // 2, y0 + 65), title, font=F(BOLD, 52), fill=col if on else GREY, anchor="mm")
        d.text((W // 2, y0 + 200), rows[0], font=F(BOLD, 130), fill=WHITE if on else GREY, anchor="mm")
        d.text((W // 2, y0 + 330), rows[1], font=F(SANS, 50), fill=WHITE if on else GREY, anchor="mm")
        d.text((W // 2, y0 + 400), rows[2], font=F(SANS, 50), fill=col if on else GREY, anchor="mm")
    return img


def s_file(lit: bool) -> Image.Image:
    img = base("THE FILE", "CLAUDE.md", "read at the start of every session")
    d = panel(img, "weather-app/")
    f, y = F(MONO, 44), MID_Y + 130
    rows = [("├── CLAUDE.md", YELLOW if lit else GREY), ("├── pyproject.toml", WHITE), ("├── src/weather/", WHITE),
            ("├── tests/", WHITE), ("└── README.md", WHITE)]
    for t, c in rows:
        if t.endswith("CLAUDE.md") and lit:
            d.rounded_rectangle((60, y - 12, W - 60, y + 62), radius=12, fill="#2A2F12")
            d.text((W - 90, y + 25), "← Claude reads this first", font=F(BOLD, 34), fill=YELLOW, anchor="rm")
        d.text((90, y), t, font=F(MONOB, 44) if c == YELLOW else f, fill=c)
        y += 100
    d.text((W // 2, MID_Y + MID_H - 150), "Plain Markdown in your repo root.", font=F(SANS, 42), fill=GREY, anchor="mm")
    d.text((W // 2, MID_Y + MID_H - 90), "Loaded into every session.", font=F(SANS, 42), fill=GREY, anchor="mm")
    return img


RUN1 = [
    ("> Run the tests and tell me if", WHITE), ("  they pass.", WHITE), ("", WHITE),
    ("● Bash(ls -a; cat pyproject.toml)", BLUE),
    ("● Bash(uv run pytest)", BLUE),
    ("  FAILED test_fetch_pune", RED), ("    TimeoutError: timed out", GREY),
    ("  FAILED test_fetch_goa_in_f", RED), ("    TimeoutError: timed out", GREY),
    ("  == 2 failed, 1 passed in 4.10s ==", RED),
    ("● Bash(cat tests/*.py src/…)", BLUE),
    ('  """… Offline mode returns fixtures', YELLOW), ('  (used by the test suite)."""', YELLOW),
    ("● Bash(WEATHER_OFFLINE=1 uv run pytest)", BLUE),
    ("  ======= 3 passed in 0.01s =======", GREEN),
]


def s_run1(n: int, hl: set[int], vpn: bool, big: str, sub: str) -> Image.Image:
    img = base("RUN 1 · WITHOUT CLAUDE.md", big, sub, small_col=RED)
    term(img, "claude -p", RUN1[:n], hl)
    if vpn:
        d = ImageDraw.Draw(img)
        y = MID_Y + MID_H - 300
        d.rounded_rectangle((90, y, W - 90, y + 150), radius=22, fill="#2A1418", outline=RED, width=4)
        d.text((W // 2, y + 48), "API host 10.255.255.1:443", font=F(MONOB, 40), fill=WHITE, anchor="mm")
        d.text((W // 2, y + 104), "only reachable on the office VPN", font=F(SANS, 38), fill=RED, anchor="mm")
    return img


CMD_LINE = "  `WEATHER_OFFLINE=1 uv run pytest -q`"


def s_fix(typed: int) -> Image.Image:
    img = base("THE FIX", "Add one line", "to CLAUDE.md")
    d = panel(img, "CLAUDE.md")
    f, fb, lh, x, y = F(MONO, 38), F(MONOB, 38), 64, 70, MID_Y + 110
    full = ["- Run tests offline:", CMD_LINE]
    d.text((x, y), "# weather", font=fb, fill=BLUE)
    y += lh * 2
    left = typed
    for t in full:
        part = t[:max(0, left)]
        left -= len(t)
        d.text((x, y), part, font=fb, fill=YELLOW if part.strip().startswith("`") else WHITE)
        y += lh
    if typed >= sum(len(t) for t in full):
        d.text((x, y + 10), "  (real API: office VPN only)", font=f, fill=GREY)
    elif typed > 0:  # cursor
        ln = 0 if typed <= len(full[0]) else 1
        cx = x + d.textlength(full[ln][:typed - (0 if ln == 0 else len(full[0]))], font=fb)
        cy = MID_Y + 110 + lh * (2 + ln)
        d.rectangle((cx + 4, cy, cx + 24, cy + 44), fill=YELLOW)
    return img


RUN2 = [("> Run the tests and tell me if", WHITE), ("  they pass.", WHITE), ("", WHITE),
        ("● Bash(WEATHER_OFFLINE=1 uv run", BLUE), ("       pytest -q)", BLUE), ("  3 passed in 0.01s", GREEN)]


def s_run2(n: int, done: bool) -> Image.Image:
    img = base("RUN 2 · WITH CLAUDE.md", "Same prompt.", "", small_col=GREEN)
    term(img, "claude -p", RUN2[:n], {5} if done else set())
    if done:
        badge(img, "1 tool call · 7.7 s", GREEN, MID_Y + 560)
        badge(img, "was 4 calls · 23.6 s", GREY, MID_Y + 690)
    return img


TIPS = ["✓  your test command", "✓  build / run steps", "✓  what Claude keeps", "     getting wrong"]


def s_tips(n: int, init: bool) -> Image.Image:
    img = base("WHAT TO PUT IN IT", "CLAUDE.md", "short, specific, true")
    d = panel(img, "")
    y = MID_Y + 110
    for t in TIPS[:n]:
        d.text((90, y), t, font=F(BOLD, 56), fill=WHITE)
        y += 100
    if init:
        y = MID_Y + 600
        d.rounded_rectangle((80, y, W - 80, y + 260), radius=24, fill="#2A2F12", outline=YELLOW, width=4)
        d.text((W // 2, y + 80), "/init", font=F(MONOB, 96), fill=YELLOW, anchor="mm")
        d.text((W // 2, y + 190), "Claude writes the first draft", font=F(SANS, 46), fill=WHITE, anchor="mm")
    return img


def s_end() -> Image.Image:
    img = base("CLAUDE CODE IN 60s · #1", "CLAUDE.md", "one line, every session")
    d = panel(img, "")
    d.text((W // 2, MID_Y + 180), "/init", font=F(MONOB, 96), fill=YELLOW, anchor="mm")
    y = MID_Y + 340
    d.rounded_rectangle((60, y, W - 60, y + 420), radius=30, fill="#0E1220", outline=BLUE, width=6)
    d.text((W // 2, y + 90), "Claude Code in 60s", font=F(BOLD, 64), fill=YELLOW, anchor="mm")
    d.text((W // 2, y + 200), "#2 on Friday:", font=F(SANS, 52), fill=WHITE, anchor="mm")
    d.text((W // 2, y + 280), "stop burning context", font=F(BOLD, 56), fill=WHITE, anchor="mm")
    d.text((W // 2, y + 360), "follow for the next one", font=F(SANS, 40), fill=GREY, anchor="mm")
    return img


def W_at(word: str, after: float = 0.0) -> float:
    """Start time of the first word matching `word` at or after `after`."""
    for w, s, _ in WORDS:
        if w.strip(".,:").lower() == word.lower() and s >= after - 0.01:
            return s
    raise KeyError(word)


def timeline() -> list[tuple[float, callable]]:
    ev: list[tuple[float, callable]] = []
    add = lambda t, fn: ev.append((t, fn))  # noqa: E731
    add(0.0, lambda: s_hook(2))  # result in the first frame: both cards lit
    add(10.30, lambda: s_file(False))
    add(W_at("Claude", 10.9), lambda: s_file(True))
    big1, sub1 = "Run the tests.", ""
    add(15.60, lambda: s_run1(2, set(), False, big1, sub1))
    add(W_at("ask"), lambda: s_run1(4, set(), False, big1, sub1))
    add(W_at("runs", 18.5), lambda: s_run1(5, set(), False, big1, sub1))
    add(20.30, lambda: s_run1(9, set(), False, big1, sub1))
    add(W_at("two", 20.5), lambda: s_run1(10, {9}, False, "2 tests fail", sub1))
    add(W_at("because"), lambda: s_run1(10, {9}, True, "2 tests fail", sub1))
    add(W_at("digs"), lambda: s_run1(11, set(), False, "It goes digging", ""))
    add(W_at("offline", 27.0), lambda: s_run1(13, {11, 12}, False, "It goes digging", ""))
    add(W_at("runs", 29.0), lambda: s_run1(15, {14}, False, "4 tool calls", "23.6 s to get there"))
    # typing the CLAUDE.md line between "Now" and "Same"
    t0, t1 = W_at("Now"), W_at("Same", 35.0) - 0.4
    add(t0, lambda: s_fix(0))
    total = len("- Run tests offline:") + len(CMD_LINE)
    ty0 = W_at("line", 31.0)
    steps = 16
    for i in range(1, steps + 1):
        k = round(total * i / steps)
        add(ty0 + (t1 - ty0) * i / steps, lambda k=k: s_fix(k))
    s2 = W_at("Same", 35.0)
    add(s2, lambda: s_run2(2, False))
    add(W_at("command", 36.5), lambda: s_run2(5, False))
    add(W_at("three", 37.0), lambda: s_run2(6, True))
    add(W_at("Put"), lambda: s_tips(1, False))
    add(W_at("your", 40.0), lambda: s_tips(2, False))
    add(W_at("anything"), lambda: s_tips(4, False))
    add(W_at("Type"), lambda: s_tips(4, True))
    add(AUDIO_END - 0.2, s_end)
    ev.sort(key=lambda e: e[0])
    return ev


# ---------------------------------------------------------------- captions
REPL = {"timeout": "time out"}
KEY = {"claude.md", "24", "eight", "two", "three", "offline", "/init", "pytest", "one"}


def tokens() -> list[list]:
    ws = [list(w) for w in WORDS if w[2] <= AUDIO_END + 0.05]
    out, i = [], 0
    while i < len(ws):
        a = [w[0].strip(",.").lower() for w in ws[i:i + 4]]
        if a[:4] == ["claude", "dot", "m", "d"]:
            punct = ws[i + 3][0][-1] if ws[i + 3][0][-1] in ".,:" else ""
            out.append(["CLAUDE.md" + punct, ws[i][1], ws[i + 3][2]]); i += 4; continue
        if a[:2] == ["slash", "init"]:
            out.append(["/init", ws[i][1], ws[i + 1][2]]); i += 2; continue
        w = ws[i]
        w[0] = REPL.get(w[0].lower(), w[0])
        out.append(w); i += 1
    return out


def phrases() -> list[tuple[float, float, str]]:
    out, group = [], []
    ws = tokens()
    for i, w in enumerate(ws):
        group.append(w)
        if len(group) == 3 or w[0].endswith((".", ",", ":", "?")) or i == len(ws) - 1:
            out.append((group[0][1], group[-1][2], " ".join(g[0] for g in group).rstrip(",:")))
            group = []
    merged: list = []
    for s0, e0, t in out:
        if merged and len(t.split()) == 1 and s0 - merged[-1][1] < 0.4 and len(merged[-1][2].split()) < 4:
            ps, _, pt = merged.pop()
            merged.append((ps, e0, f"{pt} {t}"))
        else:
            merged.append((s0, e0, t))
    fixed = []
    for i, (s, e, t) in enumerate(merged):
        nxt = merged[i + 1][0] if i + 1 < len(merged) else e + 0.3
        if t.startswith("with it"):  # Whisper lost the full stop before "With it"
            t = "W" + t[1:]
        fixed.append((s, max(e, min(nxt, e + 0.35)), t))
    return fixed


def ts(t: float, sep: str) -> str:
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",") if sep == "," else f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_subs(ph) -> Path:
    (OUT / "cc60_claude_md.en.srt").write_text(
        "".join(f"{i}\n{ts(s, ',')} --> {ts(e, ',')}\n{t}\n\n" for i, (s, e, t) in enumerate(ph, 1)))
    style = ("Style: Cap,DejaVu Sans,78,&H00FFFFFF,&H00FFFFFF,&H00201210,&H00000000,1,0,0,0,100,100,0,0,1,6,0,"
             f"8,60,60,{CAP_Y},1")
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
            "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
            "MarginV,Encoding\n" + style + "\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,"
            "Effect,Text\n")

    def colour(t: str) -> str:
        return " ".join(("{\\c&H3BD4FF&}" + w + "{\\c&HFFFFFF&}") if w.strip(".,:").lower() in KEY else w
                        for w in t.split())
    ass = OUT / "_captions.ass"
    ass.write_text(head + "".join(f"Dialogue: 0,{ts(s, '.')},{ts(e, '.')},Cap,,0,0,0,,{colour(t)}\n" for s, e, t in ph))
    return ass


# ---------------------------------------------------------------- main
def main() -> None:
    OUT.mkdir(exist_ok=True)
    ev = timeline()
    if "--still" in sys.argv:
        for a in sys.argv[sys.argv.index("--still") + 1:]:
            t = float(a)
            fn = [f for s, f in ev if s <= t][-1]
            fn().save(OUT / f"_still_{a}.png")
        return
    frames = OUT / "_frames"
    frames.mkdir(exist_ok=True)
    lines = []
    for i, (s, fn) in enumerate(ev):
        e = ev[i + 1][0] if i + 1 < len(ev) else TOTAL
        p = frames / f"{i:03d}.png"
        fn().save(p)
        lines += [f"file '{p}'", f"duration {e - s:.3f}"]
    lines.append(f"file '{frames / f'{len(ev) - 1:03d}.png'}'")
    lst = OUT / "_frames.txt"
    lst.write_text("\n".join(lines) + "\n")
    ass = write_subs(phrases())
    out = OUT / "cc60_claude_md.mp4"
    fc = (f"[0:v]fps=30,format=yuv420p,subtitles={ass}[v];"
          f"[1:a]atrim=0:{AUDIO_END},afade=t=out:st={AUDIO_END - 0.15}:d=0.15,apad=pad_dur={END_HOLD},"
          "loudnorm=I=-15:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(NARR),
                    "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.2f}",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-r", "30", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-movflags", "+faststart", str(out)], check=True)
    print(out, f"{TOTAL:.1f}s", len(ev), "keyframes")


if __name__ == "__main__":
    main()
