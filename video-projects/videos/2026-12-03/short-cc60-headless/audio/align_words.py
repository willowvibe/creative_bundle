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
PROMPT = "Claude Code, claude -p, docstring, Haiku, bash loop, paise, diff."

# narration phrase -> (whisper tokens it shows up as, what the caption should read)
ALIASES = {
    "twenty files": (["20", "files"], "20 files"),
    "twenty prompts": (["20", "prompts"], "20 prompts"),
    "thirty-six": (["36"], "36"),
    "five cents": (["5", "cents"], "5¢"),
    "claude dash p": (["Claude", "-p"], "claude -p"),
    "one-line": (["one", "line"], "one-line"),
    "two minutes": (["2", "minutes"], "2 minutes"),
    "every one": (["everyone"], "every one"),
    "tests": (["test"], "tests"),
    "pass": (["pause"], "pass"),
    "costs": (["cost"], "costs"),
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
    # whisper drifted ~0.5 s on this take over a long file, so transcribe pause-to-pause chunks and offset them
    import re as _re, subprocess as _sp, numpy as _np
    log = _sp.run(["ffmpeg", "-nostats", "-i", str(HERE / "narration.wav"), "-af", "silencedetect=noise=-35dB:d=0.25",
                   "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in _re.findall(r"silence_start: ([0-9.]+)", log)]
    ends = [float(x) for x in _re.findall(r"silence_end: ([0-9.]+)", log)]
    cuts = [0.0] + [(a + b) / 2 for a, b in zip(starts, ends)]
    import wave as _wave
    with _wave.open(str(HERE / "narration.wav")) as wf:
        sr = wf.getframerate(); pcm = _np.frombuffer(wf.readframes(wf.getnframes()), _np.int16).astype(_np.float32) / 32768
    if sr != 16000:
        pcm = _np.interp(_np.arange(0, len(pcm), sr / 16000), _np.arange(len(pcm)), pcm).astype(_np.float32)
    cuts.append(len(pcm) / 16000)
    heard = []
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 0.2:
            continue
        seg_pcm = pcm[int(a * 16000):int(b * 16000)]
        segments, _ = model.transcribe(seg_pcm, word_timestamps=True, initial_prompt=PROMPT, condition_on_previous_text=False)
        heard += [(w.word.strip(), round(a + w.start, 3), round(a + w.end, 3)) for seg in segments for w in seg.words]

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
