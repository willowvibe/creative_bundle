"""Speaking shots of the కరెంట్ పోయింది pilot on MiniMax H3 (Modal H100), Ep1's v2_h3_lipsync rules built in.

usage: python3 run_h3.py s02 s07 s11 s12 [--seed N] [--workers N]
Still: ../stills/picks/<id>.webp cropped 4% (Flow sparkle). Audio: audio/<id>.wav (voice_lines.py).
Out: clips/<id>.mp4 (cut at the voice end, last frame held to the slice, original voice laid back); ledger clips/_h3_runs.json.
The s03 probe (2026-12-03) blinked and winked when the prompt said nothing about eyes, so every prompt now asks for
open eyes, a still head and closed lips in pauses.
"""
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from pathlib import Path

HERE = Path(__file__).resolve().parent
RPC = "/mnt/data2/git_repos/creative_repos/runpod-comfyui/.venv/bin/rpc"
CLIPS = HERE / "clips"
LEDGER = CLIPS / "_h3_runs.json"
FPS, AFTER_VOICE = 24, 0.08

WHO = {
    "s02": ("Chinna, a 9-year-old Telugu boy in a faded red shirt", "shouts excitedly to his mother in the kitchen",
            "standing in a dark kitchen doorway at night, moonlight on his face"),
    "s03": ("Amma, a Telugu woman in a green saree with jasmine in her hair", "speaks calmly to her son at the doorway",
            "a dark village kitchen lit only by the blue flame of a brass kerosene stove"),
    "s07": ("Nanna, a Telugu man with a thick moustache, white vest and towel on his shoulder",
            "speaks to his family, first tired from the heat, then cheerful",
            "standing in a kitchen doorway at night, warm lantern light from inside"),
    "s11": ("Bujji, a 6-year-old Telugu girl in a yellow frock with two plaits", "complains loudly to her mother, her mouth opening wide on the very first word Amma",
            "on a straw mat on a rooftop at night by lantern light"),
    "s12": ("Amma, a Telugu woman in a green saree with jasmine in her hair",
            "speaks soothingly to her two children, smiling, holding out two halves of a papad; her lips rest closed in the pause",
            "on a straw mat on a rooftop at night by lantern light"),
}


def dur(p: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout)


def voice_end(p: Path) -> float:
    length = dur(p)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "silencedetect=noise=-35dB:d=0.15", "-f",
                          "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    if starts and (len(ends) < len(starts) or ends[-1] >= length - 0.02) and starts[-1] > 0.3:
        return starts[-1]
    return length


def h3_seconds(line: float) -> float:
    n = max(5, round(line * FPS))
    return (n + (5 - n % 17) % 17) / FPS


def prompt(i: str) -> str:
    who, act, scene = WHO[i]
    others = " Anyone else in frame stays silent and still." if i == "s11" else ""
    return (f"{who} {act} in Telugu; only they speak and their lips follow the speech exactly.{others} {scene}. "
            "Eyes stay open and steady, no blinking, no winking; head and body stay still. "
            "Lips close in every pause between phrases. After the last word they fall silent, lips closed, until the "
            "end. Static camera. Hand-painted 2D storybook style. Audio: only the voice, no music.")


def render(i: str, seed: int, ledger: dict, lock: threading.Lock) -> None:
    out, tmp = CLIPS / f"{i}.mp4", CLIPS / "_tmp" / i
    line = HERE / "audio" / f"{i}.wav"
    still = CLIPS / "_in" / f"{i}.png"
    still.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE.parent / "stills" / "picks" / f"{i}.webp"), "-vf",
                    "crop=iw*0.96:ih*0.96:0:0,scale=1376:-2", str(still)], check=True)
    line_s, speech_s = dur(line), voice_end(line)
    clip_s = h3_seconds(speech_s + AFTER_VOICE)
    cut_s, out_s = min(speech_s + AFTER_VOICE, clip_s), max(clip_s, line_s)
    padded = CLIPS / "_in" / f"{i}_pad.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(line), "-af",
                    f"atrim=end={speech_s:.3f},apad=whole_dur={ceil(clip_s * 10) / 10}", str(padded)], check=True)
    text = prompt(i)
    entry = {"seed": seed, "line_s": round(line_s, 3), "voice_end_s": round(speech_s, 3), "clip_s": round(clip_s, 3),
             "out_s": round(out_s, 3), "prompt": text}
    print(f"== {i}: voice ends {speech_s:.2f} s -> H3 {clip_s:.2f} s, out {out_s:.2f} s", flush=True)
    t0 = time.monotonic()
    try:
        shutil.rmtree(tmp, ignore_errors=True)
        cmd = [RPC, "run", "h3_lipsync", "--modal", "-o", str(tmp), "--timeout", "1800"]
        for k, v in {"image": still, "audio": padded, "prompt": text, "seconds": round(speech_s + AFTER_VOICE, 3),
                     "seed": seed, "megapixels": 0.6}.items():
            cmd += ["--set", f"{k}={v}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError((r.stderr or r.stdout).strip()[-600:])
        raw = next(iter(sorted(tmp.glob("*.mp4"))))
        hold = max(0.0, out_s - cut_s)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-i", str(line), "-filter_complex",
                        f"[0:v]trim=end={cut_s:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hold:.3f}[v];"
                        f"[1:a]apad=whole_dur={out_s:.3f}[a]", "-map", "[v]", "-map", "[a]", "-t", f"{out_s:.3f}",
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(out)],
                       check=True)
        shutil.copy(raw, CLIPS / f"{i}_raw.mp4")
        entry |= {"file": out.name, "wall_s": round(time.monotonic() - t0, 1)}
        print(f"ok {i} in {entry['wall_s']:.0f} s", flush=True)
    except Exception as exc:
        print(f"FAILED {i}: {exc}", flush=True)
        entry["error"] = str(exc)[:400]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        with lock:
            ledger[i] = entry
            LEDGER.write_text(json.dumps(ledger, indent=1, ensure_ascii=False) + "\n")


def main() -> None:
    args = sys.argv[1:]
    opt = lambda n, d: args[args.index(n) + 1] if n in args else d
    seed, workers = int(opt("--seed", 42)), int(opt("--workers", 3))
    ids = [a for a in args if a in WHO]
    CLIPS.mkdir(exist_ok=True)
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    lock = threading.Lock()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for f in [pool.submit(render, i, seed, ledger, lock) for i in ids]:
            f.result()


if __name__ == "__main__":
    main()
