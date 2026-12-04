"""Voice every line of the కరెంట్ పోయింది pilot on ElevenLabs (eleven_v4, te), kids pitched up afterwards.

usage: python3 voice_lines.py [ids...]     (key from video-editor/.env; skips files that exist)
Writes audio/<id>.mp3 (raw) and audio/<id>.wav (final, pitched for kids, 44.1 kHz mono).
"""
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "audio"
ENV = Path("/mnt/data2/git_repos/creative_repos/video-editor/.env")

VOICE = {  # 2026-12-03 picks; Amma = Janaki (probe), kids = young female voices pitched up, as Telugu dubbing does
    "amma": ("0U7pUcfIxJzwwTseQz75", 0),     # Janaki
    "nanna": ("VFbICGvBSvKmHwlI9rzA", 0),    # Jayesh M
    "chinna": ("s8acc50qGha0H0lUjoHI", 2),   # Sindhuja, +2 semitones
    "bujji": ("VpOkZm7kT3DLAxS61lOD", 4),    # Deepti, +4 semitones
    "narrator": ("ATYMJR0SnaN1mSrsnZEi", 0),  # owner's cloned voice
}
LINES = {  # script v3, locked 2026-12-03; tags are eleven_v4 delivery hints, not spoken
    "s01_chinna": ("chinna", "[startled] అయ్యో!"),
    "s01_bujji": ("bujji", "[startled] అయ్యో!"),
    "s02": ("chinna", "[excited, shouting] అమ్మా! కరెంట్ పోయింది!"),
    "s03": ("amma", "[calm, gently] అరవొద్దు చిన్నా, ఆ లాంతరు తీసుకురా. అగ్గిపెట్టె అక్కడే ఉందిలే."),
    "s07": ("nanna", "[tired, sighs] లోపల మహా ఉక్కపోతగా ఉంది. [cheerful] రండి, మేడ మీదకి పోదాం."),
    "s11": ("bujji", "[complaining, half crying] అమ్మా, చూడు! అన్నయ్య నా అప్పడం లాక్కున్నాడు!"),
    "s12": ("amma", "[smiling, soothing] సరే సరే, గొడవ పడకండి. ఇద్దరూ చెరో సగం తినేయండి."),
    "s15": ("chinna", "[disappointed groan] అప్పుడే వచ్చేసిందా…"),
    "s16": ("narrator", "[warm, slow, smiling] అప్పట్లో కరెంట్ పోతే కష్టం అనుకునేవాళ్ళం కాదు… మేడ మీద వెన్నెల, "
                        "లాంతరు వెలుగులో అమ్మ చేతి పప్పన్నం, ఆవకాయ. మీ చిన్నప్పుడు కరెంట్ పోతే ఇంట్లో ఏం చేసేవాళ్ళు? "
                        "కామెంట్స్‌లో చెప్పండి."),
}


def key() -> str:
    for line in ENV.read_text().splitlines():
        if line.startswith("ELEVENLABS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("no ELEVENLABS_API_KEY")


def tts(voice_id: str, text: str, out: Path, k: str) -> None:
    body = json.dumps({"text": text, "model_id": "eleven_v4", "language_code": "te",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": k, "Content-Type": "application/json"})
    out.write_bytes(urllib.request.urlopen(req, timeout=120).read())


def main() -> None:
    OUT.mkdir(exist_ok=True)
    k = key()
    ids = sys.argv[1:] or list(LINES)
    for i in ids:
        who, text = LINES[i]
        vid, semis = VOICE[who]
        mp3, wav = OUT / f"{i}.mp3", OUT / f"{i}.wav"
        if not mp3.exists():
            tts(vid, text, mp3, k)
        ratio = 2 ** (semis / 12)  # pitch up, keep tempo
        af = f"asetrate=44100*{ratio:.5f},aresample=44100,atempo={1 / ratio:.5f}" if semis else "anull"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-af", af, "-ac", "1", "-ar", "44100", str(wav)],
                       check=True)
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
                           capture_output=True, text=True).stdout.strip()
        print(f"{i:11s} {who:8s} {d}s  {len(text)} chars")


if __name__ == "__main__":
    main()
