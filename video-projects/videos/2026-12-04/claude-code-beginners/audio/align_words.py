"""Word timings for the UPI long: whisper medium.en on pause-to-pause chunks (no drift), written as heard.

Long videos carry no burned captions; words.json drives scene cues and the SRT, so whisper's own words (digits for
numbers) are kept. transcript.txt is checked against narration.txt by hand.
Writes audio/words.json as [[word, start, end], ...].
"""
import json
from pathlib import Path

from faster_whisper import WhisperModel

HERE = Path(__file__).resolve().parent
PROMPT = "Claude Code, CLAUDE.md, slash init, uv, UPI, crore, lakh, rupees, Shift and Tab, ChatGPT, Polars, pandas, DuckDB."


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

    heard = [w for w in heard if w[2] - w[1] >= 0.03]  # whisper invents zero-length words in silent chunks
    for i in range(1, len(heard)):  # never overlap the next word
        if heard[i - 1][2] > heard[i][1]:
            heard[i - 1] = (heard[i - 1][0], heard[i - 1][1], max(heard[i - 1][1] + 0.02, heard[i][1]))
    (HERE / "words.json").write_text(json.dumps([list(w) for w in heard]))
    (HERE / "transcript.txt").write_text(" ".join(w[0] for w in heard))
    print(len(heard), "words; last ends", heard[-1][2])


if __name__ == "__main__":
    main()
