# Python, decoded · Tools #2: Python 3.15 next to 3.12 with uv (Short)

Slot: **Tue 15 Dec 2026 18:30 IST** (December plan, `docs/superpowers/specs/2026-12-03-pythondecoder-december-shorts.md`).
Links to: uv long (`_kHwgFG5Ce8`, Sat 12 Dec).

## Evidence (logged 3 Dec, quiet machine, load ~1.5–1.9)

Machine: Ryzen 7 7735HS, uv 0.13.10. Both interpreters are uv's builds (python-build-standalone), so the speed
comparison is like for like: CPython 3.12.16 vs 3.15.2.

**Cold install** (`demo/cold_install.sh`, empty install + cache dirs, download included; `runs/install-20261203-2128.jsonl`):

| | try 1 | try 2 | try 3 | size |
|---|---|---|---|---|
| `uv python install 3.15` | 4.70 s | 4.20 s | 4.07 s | 113 MB |
| `uv python install 3.12` | 4.21 s | 4.26 s | 5.89 s | 105 MB |

**Same script, both versions** (`demo/bench.py`, pure Python, 5 tasks ×20; `demo/speed.sh` alternates the two;
`runs/speed-20261203-2129.jsonl` = 5 pairs × 3 rounds at scale 20. An earlier 10-pair run at scale 1 (0.14 s per
run, 3.15 ~10% faster in every pair) was overwritten by this one: same minute stamp; the scripts now stamp seconds):

| | 3.12.16 | 3.15.2 | change |
|---|---|---|---|
| whole script (median per pair) | 2.89–3.03 s | 2.54–2.57 s | **~13% faster**, every pair |
| `fib(25)` ×20 (function calls) | 0.163 s | 0.109 s | −33% |
| objects (`__slots__` class) | 0.52 s | 0.34 s | −34% |
| dict word count | 0.51–0.54 s | 0.44–0.45 s | −15% |
| sort strings | 1.18–1.24 s | 1.13–1.18 s | ~−5% |
| nbody (float maths) | 0.50–0.51 s | 0.50–0.51 s | **no change** |

**Two versions, one folder** (`demo/shop/`, `uv init --python 3.12`; `runs/two_versions.txt`):
`.python-version` = 3.12 → `uv run main.py` = 3.12.16; `lazy import json` (3.15 syntax) runs on 3.15.2 and is a
`SyntaxError` on the project's 3.12.

**Gotcha** (`runs/venv_swap_gotcha.txt`): inside the project, `uv run --python 3.15 …` *removes the project's
`.venv` and rebuilds it on 3.15*; the next plain `uv run` removes it again and rebuilds on 3.12. `uv run --isolated
--python 3.15 …` (or `--no-project`, or `uvx --python 3.15`) leaves the project venv untouched (same inode, still
3.12.16).

Not claimed: anything about free-threaded 3.15, the JIT, or "3.15 is X% faster" in general — one small script, one
laptop.

## Hook candidates (owner picks)

1. **"Python 3.15 in 4 Seconds. My 3.12 Project Didn't Notice."** — install time + no breakage; the gotcha is the
   middle beat ("one flag keeps it that way").
2. **"Same Script, 13% Faster on Python 3.15 — Except the Maths."** — leads with the speed race; the nbody
   no-change is the twist; install in 4 s is the how.
3. Club both: open on the race (3.12 vs 3.15 side by side, 13%), then "and installing 3.15 took 4 seconds, without
   touching my 3.12 project" + the `--isolated` gotcha.

## Status

- 3 Dec: evidence logged; owner picked hook 3 (club both). Narration 773 ElevenLabs chars (one take, subscription),
  54.9 s; word timings via faster-whisper (video-editor/.venv). Renderer `make_short.py` (from Tools #1).
- agy QA pass 1: fixed "4 cold tries" (back to the 3 logged: 4.1–4.7 s; 4.02 s is uv's own timer in the take), hook
  not readable on mute by 2.5 s (race now plays at a labelled 1.5×, "13% less time" at 2.25 s), the dim slicing the
  "deletes .venv" pill, trap continuity (bottom terminal titled "uv run main.py put 3.12 back"), note rows too late,
  per-task % ahead of narration, harsh SFX, missing typing clicks, a caption merging across a full stop. Kept on
  purpose: narration "13% faster" / "a third faster" vs screen "13% less time" / "−33%" (understates the speed-up).
- agy QA pass 2: no must-fix. Polished: 1-frame early caption at the end cut, flame/label spacing, per-task % here.
- v3 final: `out/tools_uv_python.mp4` = `short-tools-uv-python.mp4`, 55.4 s, −15.2 LUFS, peak −1.3 dBFS, SRT
  `out/tools_uv_python.en.srt`. `publish.yaml` set for **Tue 15 Dec 18:30 IST**. NOT uploaded; waits for the owner.
