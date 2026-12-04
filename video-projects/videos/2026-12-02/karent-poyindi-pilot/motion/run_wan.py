"""Motion shots of the కరెంట్ పోయింది pilot on Wan 2.2 I2V (Modal RTX PRO 6000, ~$0.07 a 5-s clip).

usage: python3 run_wan.py s04 s05 ... [--seed N] [--workers N]
Start frame: ../stills/picks/<id>.webp cropped 4% (Flow sparkle) at 1280x720. Out: raw/<id>.mp4 (81 frames, 16 fps);
fitting to the slot (retime/trim) and light changes (s01 blackout, s15 lights) happen in the edit.
Tests 2026-12-03: s01 and s10 held the painted style.
"""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RPC = "/mnt/data2/git_repos/creative_repos/runpod-comfyui/.venv/bin/rpc"
NEG = "blurry, distorted face, extra fingers, text, watermark, photoreal, 3d render, low quality, flicker, camera shake, cut"
TAIL = " Gentle, calm motion. Single continuous take, static camera."
MOTION = {
    "s01": "The ceiling fan turns, steam rises from the pot, the woman slowly stirs the yellow dal with a ladle, the blue "
           "stove flame flickers. Nobody else in frame.",
    "s04": "The man touches the match flame to the lantern wick, the wick catches and warm amber light slowly grows and "
           "spreads across the dark room and the boy's face. Nobody else in frame.",
    "s05": "The woman's hand pumps the brass plunger twice, the blue flame grows taller under the pot, the yellow dal "
           "bubbles and steam rises. Nobody else in frame.",
    "s06": "The papad in the ladle puffs up and dripping oil falls back into the kadai, the oil bubbles, rice steam drifts "
           "past the lantern glow. Nobody else in frame.",
    "s09": "The woman scoops a ladle of hot rice onto the boy's plate, steam rises, the boy and the girl lean in eagerly, "
           "the lantern flame flickers. The man at the edge stays still.",
    "s10": "The ghee slowly melts into the hot rice, steam curls up from the rice and dal, the lantern flame flickers "
           "softly. No people.",
    "s13": "The man slowly waves the round palm-leaf fan toward the children, the children eat rice with their hands and "
           "smile, the lantern flame sways. Nobody else in frame.",
    "s14": "The boy slowly moves his finger across the sky tracing stars, the woman gently strokes the sleeping girl's "
           "hair, the lantern flame flickers. Nobody else in frame.",
    "s15": "One by one, warm electric lights switch on in the windows of the houses, a street light flickers on, the "
           "moonlit night stays calm. No people.",
}


def run(i: str, seed: int) -> str:
    src = HERE / "_in" / f"{i}.png"
    src.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE.parent / "stills" / "picks" / f"{i}.webp"), "-vf",
                    "crop=iw*0.96:ih*0.96:0:0,scale=1280:720", str(src)], check=True)
    tmp = HERE / f"_raw_{i}"
    shutil.rmtree(tmp, ignore_errors=True)
    cmd = [RPC, "run", "wan22_i2v", "--modal", "-o", str(tmp), "--timeout", "1800",
           "--set", f"image={src}", "--set", f"prompt=Hand-painted 2D storybook animation. {MOTION[i]}{TAIL}",
           "--set", f"negative={NEG}", "--set", f"seed={seed}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return f"FAILED {i}: {(r.stderr or r.stdout)[-300:]}"
    (HERE / "raw").mkdir(exist_ok=True)
    shutil.copy(next(tmp.glob("*.mp4")), HERE / "raw" / f"{i}.mp4")
    return f"ok {i}"


def main() -> None:
    a = sys.argv[1:]
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 7
    workers = int(a[a.index("--workers") + 1]) if "--workers" in a else 4
    ids = [x for x in a if x in MOTION]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for line in pool.map(lambda i: run(i, seed), ids):
            print(line, flush=True)


if __name__ == "__main__":
    main()
