"""Captions (SRT) for upload: Whisper word timings with Whisper's mishearings fixed to the script's spelling.

usage: python3 make_srt.py [--offset 4.0]   -> out/ccb.en.srt  (offset = intro length in the uploaded cut)
Copied from EP3; the FIX table is the Claude Code long's.
"""
import argparse
import json
import re
from pathlib import Path

P = Path(__file__).resolve().parent
FIX = [  # (whisper words, script words) for the few spots repunctuate() can't fix; Indian/British spelling
    (["analyzed"], ["analysed"]),
]


def ts(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def merge_split_tokens(words: list) -> list:
    """Whisper splits '3.15' into '3' + '.15', '19,000' into '19' + ',000' and 'ready-made' into 'ready' + '-made': join them back."""
    out: list = []
    for w in words:
        if out and re.match(r"^(\.\d|,\d|-made|-only|-C\b)", w[0]):
            out[-1] = [out[-1][0] + w[0], out[-1][1], w[2]]
        else:
            out.append(list(w))
    return out


def repunctuate(words: list) -> list:
    """Keep whisper's timings but take each word's text and punctuation from audio/narration.txt.
    Where whisper wrote digits for spoken numbers, its digits stay and get the narration's closing punctuation."""
    import difflib
    script = (P / "audio/narration.txt").read_text().split()
    key = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
    sm = difflib.SequenceMatcher(None, [key(w) for w in script], [key(w[0]) for w in words], autojunk=False)
    out = [list(w) for w in words]
    for op, a, b, c, d in sm.get_opcodes():
        if op == "equal":
            for k in range(d - c):
                out[c + k][0] = script[a + k]
        elif op == "replace" and d > c:
            tail = re.search(r"[.,:;?!]*$", script[b - 1]).group()
            for k in range(c, d):
                out[k][0] = re.sub(r"[.,:;?!]+$", "", out[k][0]) or out[k][0]
            if script[a][:1].isupper() and out[c][0][:1].islower():
                out[c][0] = out[c][0][:1].upper() + out[c][0][1:]
            out[d - 1][0] += tail
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offset", type=float, default=0.0)
    a = ap.parse_args()
    words = repunctuate(merge_split_tokens(json.load(open(P / "audio/words.json"))))
    out, i = [], 0
    while i < len(words):
        for src, dst in FIX:
            if [w[0] for w in words[i:i + len(src)]] == src:
                s, e = words[i][1], words[i + len(src) - 1][2]
                out += [[d, s, e] for d in dst]
                i += len(src)
                break
        else:
            out.append(words[i])
            i += 1
    for k, w in enumerate(out):  # thousands get a comma (2547 -> 2,547); years 2016-2026 stay as they are
        m = re.fullmatch(r"(\d{4})([.,?]?)", w[0])
        if m and not 2016 <= int(m.group(1)) <= 2026:
            out[k] = [f"{int(m.group(1)):,}{m.group(2)}", w[1], w[2]]
    for k, w in enumerate(out):  # the language is "Python"; the command word after "uv" stays lowercase
        if re.fullmatch(r"python[.,]?", w[0]) and not (k and out[k - 1][0] == "uv"):
            out[k] = ["P" + w[0][1:], w[1], w[2]]
    cues, cur = [], []
    for w in out:
        cur.append(w)
        text = " ".join(x[0] for x in cur)
        if len(text) > 38 or re.search(r"[.?!,]$", w[0]) and len(text) > 18:
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)
    lines = []
    for n, c in enumerate(cues, 1):
        end = c[-1][2]
        if n < len(cues):
            end = min(end + 0.3, cues[n][0][1])
        lines.append(f"{n}\n{ts(c[0][1] + a.offset)} --> {ts(end + a.offset)}\n{' '.join(x[0] for x in c)}\n")
    TEXTFIX = [("typed 4 prompts", "I typed four prompts"), ("All 32 paths", "All 32 pass"),
               ("October 2026 2,547", "October 2026: 2,547"),
               ("October 2026 Thanks,", "October 2026."), ("It runs the tool for October 2026.", "It runs the tool for October 2026,"),
               ("\ncan read your files", "\nIt can read your files"), ("You also see the mode", "You'll also see the mode"),
               (" 6 %", " 6%"), (" 23 %", " 23%")]
    for a_, b_ in TEXTFIX:
        lines = [l.replace(a_, b_) for l in lines]
    (P / "out").mkdir(exist_ok=True)
    (P / "out/ccb.en.srt").write_text("\n".join(lines), encoding="utf-8")
    print(len(cues), "captions")


if __name__ == "__main__":
    main()
