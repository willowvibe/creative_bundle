"""Generate the laddu narration per scene with ElevenLabs (key in video-editor/.env).

Reads the `narration: |` blocks from ../narration.md and writes sNN.mp3 here, one per scene, so the
edit can place each scene's voice on its own beat. Skips scenes that already have a file.
Usage: python3 make_voice.py [scene numbers to regenerate...]
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = HERE.parents[4] / "video-editor/.env"
VOICE = "ATYMJR0SnaN1mSrsnZEi"   # owner's cloned voice (DeveeKitchen)
MODEL = "eleven_v4"


def key() -> str:
    for line in ENV.read_text().splitlines():
        if line.startswith("ELEVENLABS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"no ELEVENLABS_API_KEY in {ENV}")


def scenes() -> list[str]:
    md = (HERE.parent / "narration.md").read_text()
    out = []
    for block in re.split(r"^## Scene \d+.*$", md, flags=re.M)[1:]:
        m = re.search(r"^narration: \|\n((?:  .*\n?)+)", block, flags=re.M)
        out.append(" ".join(l.strip() for l in m.group(1).splitlines() if l.strip()))
    return out


def tts(text: str, prev: str, nxt: str) -> bytes:
    body = json.dumps({
        "text": text, "model_id": MODEL, "language_code": "te",
        "previous_text": prev, "next_text": nxt,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.2,
                           "use_speaker_boost": True, "speed": 1.0},
    }).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
        data=body, method="POST",
        headers={"xi-api-key": key(), "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def main() -> None:
    texts = scenes()
    redo = {int(a) for a in sys.argv[1:]}
    chars = 0
    for i, t in enumerate(texts, 1):
        out = HERE / f"s{i:02d}.mp3"
        if out.exists() and i not in redo:
            continue
        prev = texts[i - 2] if i > 1 else ""
        nxt = texts[i] if i < len(texts) else ""
        out.write_bytes(tts(t, prev, nxt))
        chars += len(t)
        print(f"s{i:02d}: {len(t)} chars -> {out.name}")
    print("chars billed this run:", chars)


if __name__ == "__main__":
    main()
