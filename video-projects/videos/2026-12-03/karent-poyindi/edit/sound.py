"""Sound for the కరెంట్ పోయింది pilot: one PoYo music bed (~$0.10) and ElevenLabs sound effects (~$0.002/s).

usage: python3 sound.py music | sfx | all        (skips files that exist; log in audio/sound.json)
Freesound would mean downloading files, so effects are generated instead (2026-12-03).
"""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
OUT = HERE / "audio"
LOG = OUT / "sound.json"
ENV = dict(l.split("=", 1) for l in Path("/mnt/data2/git_repos/creative_repos/video-editor/.env").read_text().splitlines()
           if "=" in l and not l.startswith("#"))
POYO = ENV["POYO_API_KEY"].strip().strip("'\"")
XI = ENV["ELEVENLABS_API_KEY"].strip().strip("'\"")

MUSIC = ("Instrumental nostalgic lullaby for a 1990s South Indian village family night under the moon. Soft bansuri "
         "flute and gentle veena over a warm tanpura drone, very light hand percussion, tender, cozy, unhurried, "
         "a little playful. Quiet and spacious so dialogue sits on top. No vocals.")

SFX = {  # episode additions (2026-12-03); pilot sounds are copied into audio/
    "dog_far": ("A single dog barking a few times far away in a quiet Indian town at night", 4),
    "popu": ("Mustard seeds crackling and popping in hot oil in a small iron ladle, then poured into dal with a sizzle burst", 5),
    "oil_drip": ("A slotted ladle lifting fried papads out of hot oil, oil dripping back, a light crisp clatter on a steel plate", 4),
    "crunch": ("A little girl taking a crunchy bite of a crispy papad, then a tiny giggle", 3),
    "stairs": ("Bare feet climbing concrete stairs, steel vessels gently clinking", 5),
    "splash_hiss": ("Water splashed by hand onto hot concrete, a soft sizzling hiss", 4),
    "mat_unroll": ("A straw mat being unrolled on a concrete floor, then a steel jug set down", 4),
    "radio_far": ("A distant old transistor radio playing indistinct talk and faint music, heard across rooftops at night", 8),
    "kids_far": ("Children laughing and calling playfully far away across rooftops at night", 6),
    "cycle_bell": ("A bicycle bell ringing twice in a street far below", 2),
    "chewing": ("A little girl chewing happily, then a soft giggle", 3),
    "gasp_gulp": ("A boy gasping at spicy food, then gulping water from a steel tumbler", 4),
    "moths": ("Moths fluttering softly around a lantern, quiet crickets", 5),
    "mosquito": ("A single mosquito whine passing by and fading away", 3),
    "train_far": ("A distant train horn and a faint rumble across the night", 6),
    "hum": ("A woman softly humming a gentle South Indian lullaby melody, wordless, close and intimate", 7),
    "sheet_flap": ("A light cotton bedsheet being shaken out and draped softly", 2),
}


def log() -> dict:
    return json.loads(LOG.read_text()) if LOG.exists() else {}


def save(d: dict) -> None:
    LOG.write_text(json.dumps(d, indent=1) + "\n")


def music() -> None:
    out = OUT / "music_bed.wav"
    if out.exists():
        print("have music_bed")
        return
    d = log()
    c = httpx.Client(base_url="https://api.poyo.ai", headers={"Authorization": f"Bearer {POYO}"}, timeout=180)
    r = c.post("/api/generate/submit", json={"model": "generate-music", "input": {
        "prompt": MUSIC, "custom_mode": False, "mv": "V4_5PLUS", "instrumental": True}})
    r.raise_for_status()
    tid = r.json().get("data", r.json())["task_id"]
    d["music"] = {"task_id": tid, "prompt": MUSIC}
    save(d)
    print("music submitted", tid, flush=True)
    for _ in range(120):
        time.sleep(10)
        s = c.get(f"/api/generate/status/{tid}").json()
        s = s.get("data", s)
        if s.get("status") == "finished":
            url = s["files"][0].get("audio_url") or s["files"][0]["file_url"]
            mp3 = OUT / "music_bed.mp3"
            mp3.write_bytes(httpx.get(url, timeout=300, follow_redirects=True).content)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(out)],
                           check=True)
            d["music"].update({"file": out.name, "credits": s.get("credits_amount")})
            save(d)
            print("music ok, credits", s.get("credits_amount"), flush=True)
            return
        if s.get("status") == "failed":
            raise SystemExit(f"music failed: {s.get('error_message')}")
    raise SystemExit("music still pending after 20 min")


def sfx() -> None:
    d = log()
    for sid, (prompt, secs) in SFX.items():
        out = OUT / f"sfx_{sid}.wav"
        if out.exists():
            continue
        body = json.dumps({"text": prompt, "duration_seconds": secs, "prompt_influence": 0.5}).encode()
        req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                                     data=body, headers={"xi-api-key": XI, "Content-Type": "application/json"})
        mp3 = OUT / f"sfx_{sid}.mp3"
        mp3.write_bytes(urllib.request.urlopen(req, timeout=180).read())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(out)],
                       check=True)
        d.setdefault("sfx", {})[sid] = {"prompt": prompt, "seconds": secs}
        save(d)
        print("sfx ok", sid, flush=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    what = (sys.argv[1:] or ["all"])[0]
    if what in ("sfx", "all"):
        sfx()
    if what in ("music", "all"):
        music()
