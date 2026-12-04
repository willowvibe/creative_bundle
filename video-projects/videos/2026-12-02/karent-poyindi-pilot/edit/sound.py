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

SFX = {  # id: (prompt, seconds)
    "fan_hum": ("Old ceiling fan humming and ticking slowly in a small room at night, steady, no music", 6),
    "power_off": ("Ceiling fan and electric hum suddenly cut off in a power failure, the fan winds down to silence", 3),
    "crickets": ("Calm Indian village night ambience, crickets and distant frogs, very gentle breeze, no voices", 22),
    "stove_hiss": ("Kerosene pressure stove burning with a steady soft roaring hiss, close up", 6),
    "stove_pump": ("Two quick pumps of a brass kerosene stove plunger, then the flame roars louder", 4),
    "match": ("A single wooden match struck and flaring alight, then a small oil lamp wick catching fire", 3),
    "sizzle": ("Papad frying in hot oil in an iron pan, soft crackling sizzle only, no metal clinks, no utensil sounds", 6),
    "ladle": ("Steel ladle scooping cooked rice from a steel pot and tapping onto a steel plate", 3),
    "palm_fan": ("Slow soft whoosh of a hand-held palm leaf fan waving back and forth", 5),
    "lights_on": ("Distant electricity coming back on across a village at night: a tube light flickering and buzzing on",
                  4),
    "kids_groan": ("Children on a rooftop at night groaning playfully in disappointment, short", 2),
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
