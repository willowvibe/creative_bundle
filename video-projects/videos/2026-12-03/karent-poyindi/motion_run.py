"""Motion for the new episode shots on Modal: H3 I2V (people) or Wan 2.2 (objects), per shots.json `model`.
usage: python3 motion_run.py [ids...]  -> motion/<id>.mp4 ; seed 7 ; skips existing.
H3 I2V = the h3_lipsync graph with a silent track and "lips closed" (owner-approved split, 2026-12-03).
"""
import json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
RPC = "/mnt/data2/git_repos/creative_repos/runpod-comfyui/.venv/bin/rpc"
OUT = HERE / "motion"; IN = OUT / "_in"
import os
SEED = int(os.environ.get("SEED", "7"))
NEG = "blurry, distorted face, extra fingers, text, watermark, photoreal, 3d render, low quality, flicker, camera shake, cut"
TAIL = " Gentle, calm motion. Static camera, single continuous take. Hand-painted 2D storybook animation style."

def run(s: dict) -> str:
    i = s["id"]; out = OUT / f"{i}.mp4"
    if out.exists():
        return f"have {i}"
    src = HERE / "stills" / "picks" / f"{i}.webp"
    tmp = OUT / f"_raw_{i}"; shutil.rmtree(tmp, ignore_errors=True)
    if s["model"] == "h3":
        png = IN / f"{i}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "crop=iw*0.96:ih*0.96:0:0,scale=1376:-2", str(png)], check=True)
        prompt = s["motion"] + " Nobody speaks; everyone's lips stay closed." + TAIL + " Audio: quiet night ambience only."
        cmd = [RPC, "run", "h3_lipsync", "--modal", "-o", str(tmp), "--timeout", "1800", "--set", f"image={png}",
               "--set", f"audio={IN / 'silence.wav'}", "--set", f"prompt={prompt}", "--set", "seconds=5.0",
               "--set", f"seed={SEED}", "--set", "megapixels=0.92"]
    else:
        png = IN / f"{i}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "crop=iw*0.96:ih*0.96:0:0,scale=1280:720", str(png)], check=True)
        cmd = [RPC, "run", "wan22_i2v", "--modal", "-o", str(tmp), "--timeout", "1800", "--set", f"image={png}",
               "--set", f"prompt=Hand-painted 2D storybook animation. {s['motion']}{TAIL}", "--set", f"negative={NEG}", "--set", f"seed={SEED}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return f"FAILED {i}: {(r.stderr or r.stdout)[-300:]}"
    shutil.copy(next(tmp.glob("*.mp4")), out); shutil.rmtree(tmp, ignore_errors=True)
    return f"ok {i} ({s['model']})"

def main() -> None:
    IN.mkdir(parents=True, exist_ok=True)
    if not (IN / "silence.wav").exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "5.2", str(IN / "silence.wav")], check=True)
    shots = [s for s in json.loads((HERE / "shots.json").read_text())["shots"] if not s.get("reuse")]
    want = set(sys.argv[1:])
    shots = [s for s in shots if not want or s["id"] in want]
    h3 = [s for s in shots if s["model"] == "h3"]; wan = [s for s in shots if s["model"] == "wan"]
    with ThreadPoolExecutor(max_workers=3) as a, ThreadPoolExecutor(max_workers=4) as b:
        futs = [a.submit(run, s) for s in h3] + [b.submit(run, s) for s in wan]
        for f in futs:
            print(f.result(), flush=True)

if __name__ == "__main__":
    main()
