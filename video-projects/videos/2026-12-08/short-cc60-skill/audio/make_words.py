"""Word timings for the CC60 #3 narration (faster-whisper small.en).

Run with video-editor's venv:
  /mnt/data2/git_repos/creative_repos/video-editor/.venv/bin/python audio/make_words.py
"""
import json
from pathlib import Path

from faster_whisper import WhisperModel

HERE = Path(__file__).resolve().parent
PROMPT = "Claude Code, SKILL.md, Decimal, Python, MCP server, float, type hints."

model = WhisperModel("medium.en", device="cpu", compute_type="int8")
segments, _ = model.transcribe(str(HERE / "narration.wav"), word_timestamps=True, initial_prompt=PROMPT,
                               condition_on_previous_text=False)
words = []
for seg in segments:
    for w in seg.words:
        words.append([w.word.strip(), round(w.start, 3), round(w.end, 3)])
(HERE / "words.json").write_text(json.dumps(words))
print(len(words), "words")
for w in words[:12]:
    print(w)
