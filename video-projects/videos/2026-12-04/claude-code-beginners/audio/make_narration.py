"""Generate the Claude Code for beginners long narration with the ElevenLabs API (key in video-editor/.env).

The ElevenLabs MCP key is invalid, so this calls the API directly.
"""
import json
import os
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = HERE.parents[4] / "video-editor/.env"
VOICE = "ATYMJR0SnaN1mSrsnZEi"   # Harish - Professional
MODEL = "eleven_multilingual_v2"
SPEED = 1.0   # long video: beginner pace


def key() -> str:
    for line in ENV.read_text().splitlines():
        if line.startswith("ELEVENLABS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("no ELEVENLABS_API_KEY in video-editor/.env")


def main() -> None:
    text = (HERE / "narration.txt").read_text().strip()
    body = json.dumps({
        "text": text,
        "model_id": MODEL,
        "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.15,
                           "use_speaker_boost": True, "speed": SPEED},
    }).encode()
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/text-to-speech/" + VOICE,
        data=body, method="POST",
        headers={"xi-api-key": key(), "Content-Type": "application/json",
                 "Accept": "audio/mpeg", "output_format": "mp3_44100_128"})
    with urllib.request.urlopen(req, timeout=600) as r:
        (HERE / "narration_raw.mp3").write_bytes(r.read())
    print("wrote narration_raw.mp3", (HERE / "narration_raw.mp3").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
