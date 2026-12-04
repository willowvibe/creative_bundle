"""Align the narration text to whisper's word timings, so captions are exact and in order.

Whisper hears numbers in its own way ("six point six" -> 6 / .6),
so the narration text is the source of truth and whisper only supplies the timings.

Writes audio/words.json as [[word, start, end], ...] - one entry per caption word.
"""
import json
import re
from pathlib import Path

from faster_whisper import WhisperModel

HERE = Path(__file__).resolve().parent
PROMPT = "pandas, Polars, read_csv, scan_csv, CSV, RAM, collect, Ruff, flake8, paisa."

# narration phrase -> (whisper tokens it shows up as, what the caption should read)
ALIASES = {
    "ten runs": (["10", "runs"], "Ten runs"),
    "one gigabyte": (["1GB"], "1 GB"),
    "read csv": (["read", "CSV"], "read_csv"),
    "scan csv": (["scan", "CSV"], "scan_csv"),
    "seventeen million": (["17", "million"], "17 million"),
    "three gigabytes": (["3GB"], "3 GB"),
    "one point two": (["1", ".2"], "1.2"),
    "ten": (["10"], "10"),
    "twelve": (["12"], "12"),
    "four": (["4"], "4"),
    "ruff": (["rough"], "Ruff"),
    "flake8": (["flake", "8"], "flake8"),
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9.]", "", s.lower()).rstrip(".")


def groups(text: str) -> list[tuple[list[str], str]]:
    """Split the narration into (whisper pattern, caption word) groups.

    The caption word keeps the narration's punctuation, so the renderer can break
    phrases on sentence ends.
    """
    out: list[tuple[list[str], str]] = []
    words = text.split()
    i = 0
    while i < len(words):
        matched = False
        for phrase, (pat, disp) in ALIASES.items():
            parts = phrase.split()
            n = len(parts)
            if [w.strip(",.;:?!").lower() for w in words[i:i + n]] == parts:
                # keep any trailing punctuation from the narration
                tail = ""
                last = words[i + n - 1]
                if last and last[-1] in ".,:;?!":
                    tail = last[-1]
                out.append((pat, disp + tail))
                i += n
                matched = True
                break
        if not matched:
            w = words[i]
            if w.strip(",.;:?!").strip():
                out.append(([w.strip(",.;:?!")], w))
            i += 1
    return out


def main() -> None:
    narration = (HERE / "narration.txt").read_text()
    model = WhisperModel("medium.en", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(HERE / "narration.wav"), word_timestamps=True, initial_prompt=PROMPT,
                                   condition_on_previous_text=False)
    heard = [(w.word.strip(), round(w.start, 3), round(w.end, 3))
             for seg in segments for w in seg.words]

    words: list[list] = []
    i = 0
    for pat, disp in groups(narration):
        start = None
        for k in range(i, min(i + 8, len(heard))):
            if norm(heard[k][0]) == norm(pat[0]):
                start = k
                break
        if start is None:
            # no match: reuse the previous timing so no word is dropped
            if words:
                s = words[-1][1]
                e = round(words[-1][2] + 0.18, 3)
            else:
                s, e = 0.0, 0.3
            words.append([disp, s, e])
            continue
        n = len(pat)
        run = heard[start:start + n]
        s = run[0][1]
        e = run[-1][2]
        span = max(0.12, (e - s) / n)
        for j in range(n):
            ws = round(s + j * span, 3)
            words.append([disp if j == 0 else "", ws, round(ws + span, 3)])
        i = start + n

    # merge the alias sub-tokens into one caption word
    merged: list[list] = []
    for w in words:
        if w[0] == "" and merged:
            merged[-1][2] = w[2]
            continue
        merged.append(w)

    # whisper's timings can overlap (a long token tail running into the next word).
    # Clamp each word to end where the next one starts, so the captions never switch early.
    for i in range(len(merged) - 1):
        nxt = merged[i + 1][1]
        if merged[i][2] > nxt:
            merged[i][2] = max(merged[i][1] + 0.06, nxt)
    # a word whose start equals the previous word's start still needs its own slice
    for i in range(1, len(merged)):
        if merged[i][1] <= merged[i - 1][1]:
            merged[i][1] = round(merged[i - 1][1] + 0.06, 3)
        if merged[i][2] <= merged[i][1]:
            merged[i][2] = round(merged[i][1] + 0.12, 3)
    # last pass: nothing may run into the next word
    for i in range(len(merged) - 1):
        nxt = merged[i + 1][1]
        if merged[i][2] > nxt:
            merged[i][2] = max(merged[i][1] + 0.02, nxt)

    (HERE / "words.json").write_text(json.dumps(merged))
    print(len(merged), "words from", len(heard), "heard")
    for w in merged:
        print(w)


if __name__ == "__main__":
    main()
