# Claude Code in 60s #4: Claude Code headless in a bash loop (`claude -p`) (Short)

Slot: **Fri 18 Dec 2026 18:30 IST**. Swapped in for the secrets-hook topic (Claude refused to commit the fake key
5/5, so the hook never fired; `../short-cc60-secrets-hook/script.md`). Owner picked this from the swap pool, 3 Dec.

## Demo

- `demo/make_repo.py <dir>`: a tiny shop toolkit, 20 working modules (36 functions), **no docstrings**, 1 smoke test.
- `demo/loop.sh <repo> <log>`: the script shown on screen, one headless call per file:
  `claude -p "Add a one-line docstring to every function in $f. Edit only that file." --model haiku --allowedTools "Read Edit" --output-format json`
- `demo/loop_parallel.sh`: same call, `xargs -P 4`. `demo/run_all.sh`: seq1, par4, seq2 on fresh repos; checks with
  `count_docstrings.py` (ast), pytest, `git diff`.

## Evidence (3 Dec, Claude Code 2.1.333, `claude-haiku-5-5`; costs as reported by Claude Code, API-equivalent)

| run | wall | cost | per call | docstrings | tests | files changed | outside shop/ | lines +/− |
|---|---|---|---|---|---|---|---|---|
| seq1 | 135.6 s | $0.0520 | 5.4–7.0 s | 36/36 | pass | 20 | 0 | +36 / −0 |
| par4 (4 at a time) | **36.4 s** | $0.0541 | 5.2–9.4 s | 36/36 | pass | 20 | 0 | +36 / −0 |
| seq2 | 140.8 s | $0.0527 | 5.2–9.7 s | 36/36 | pass | 20 | 0 | +36 / −0 |

Probe (1 file): $0.0031, 6.3 s. Total spend **$0.162** (cap $0.45). 0 errors in 61 calls; turns 3 (a few 5–6).
Logs: `runs/{probe,seq1,par4,seq2}.jsonl`, `*.summary.json`, `*.diff`.

Honest catch: docstrings say "rounded to cents" in a rupee/paise shop (see the diffs) — read the diff.

## Hook candidates (owner picks)

1. **"Claude Code Documented 20 Files for 5 Cents"** — 36/36 functions, $0.052, nothing else touched.
2. **"20 Files in 36 Seconds: Claude Code in a Bash Loop"** — the parallel run (vs 136 s one at a time).
3. Club both: open on 20 files / 36 s / 5¢, then one-at-a-time vs 4-at-a-time, then "read the diff: it said cents".

## Status

- 3 Dec: evidence logged; owner picked hook 3 (club all). Narration 711 ElevenLabs chars (one take); word timings
  re-aligned pause-to-pause (whisper drifted ~0.5 s on one long pass).
- agy pass 1: fixed the on-screen loop (a `\` inside the quoted prompt would have added spaces; now a "↩" display wrap
  + the real `grep -v __init__` filter), replay-speed labels (computed from wall time), static hook (rows light up as
  spoken), hot SFX (−5 dB, colliding click removed), footer clipped by slides, note card repeating the footer.
- agy pass 2: "same ~5¢" pill over the speed label; pill tilts, missing pop, short read window. Fixed.
- v3 final: `short-cc60-headless.mp4`, 53.2 s. `publish.yaml` for **Fri 18 Dec 18:30 IST**. NOT uploaded.

## v4–v7 restructure (owner, 3–4 Dec)

Owner: v3 didn't establish what it was about — a Short needs hook → problem → explanation. New beats (owner OK'd the
outline): hook "Claude Code, no chat" → problem (20 files, 0 docstrings = 20 chat prompts + watching) → explain
(`claude -p` runs once and exits; the loop) → result (1 vs 4 at once, ~5¢) → check → catch ("cents" in a paise shop;
you still review it) → close. New narration 825 chars (one take; v3 audio in `audio/obsolete_v1/`, v3 render in
`out/v3/`). Owner said not to justify the laptop runs, then "let it be": the closing line stays.
agy pass 1 (v4): fixed a cut slicing "it.", prompt labels on their borders, a 0.7 s pill, hook/loop pacing, loop
crossfade. agy pass 2 (v5): no must-fix; polished pill swap, race lane landing on "36 seconds", pill spacing.
v7 final: `short-cc60-headless.mp4`, 54.6 s. NOT uploaded.
