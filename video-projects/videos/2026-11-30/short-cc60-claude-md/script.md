# CC60 #1: CLAUDE.md, make Claude remember your project

Short for Wed 2 Dec 2026, 18:30 IST, playlist "Claude Code in 60s", related video MCP (`R6XMc_unOYA`, public 12 Dec;
until then the 3.15 video `zDa-6B-8f-s`). No avatar.

## Evidence (real runs, 30 Nov 2026)

Claude Code 2.1.325, model claude-opus-5-5. Both runs used `claude -p "Run the tests and tell me if they pass."`
on a copy of `demo/weather-app` in an isolated folder with no CLAUDE.md above it, and the flags
`--setting-sources project --strict-mcp-config --allowedTools "Bash Read Glob Grep"`. Logs are in `demo/runs/`.

| | `runs/without.jsonl` | `runs/with.jsonl` (CLAUDE.md: `demo/CLAUDE.md.used`) |
|---|---|---|
| First test command | `uv run pytest`: 2 failed (timeouts to 10.255.255.1), 1 passed | `WEATHER_OFFLINE=1 uv run pytest -q`: 3 passed |
| Tool calls | 4 (ls + pyproject, pytest, cat tests/src, rerun offline) | 1 |
| Time | 23.6 s | 7.7 s |
| Cost (API-equivalent) | $0.12 | $0.08 |

Caveat: one run each. On screen, say "in this run" and don't call it a benchmark. Without the file Claude did find the flag
(from the docstring) and got there in the end; the point is the detour, not failure.

## Script (~120 words, ~48 s)

| # | On screen (headline strip / middle) | Narration |
|---|---|---|
| 1 | Headline: "Same prompt. One file." Middle split: ✗ 23.6 s · 2 failed vs ✓ 7.7 s · 3 passed | Same prompt, same repo. Without one file, Claude took 24 seconds and hit two failing tests. With it, 8 seconds, right first time. |
| 2 | Headline: "CLAUDE.md" | The file is CLAUDE.md. Claude Code reads it at the start of every session. |
| 3 | Terminal replay of run 1: `uv run pytest` → `2 failed, 1 passed`, timeout line highlighted | First run. I ask it to run the tests. It runs plain pytest, and two tests time out, because my API is only reachable on the office VPN. |
| 4 | Replay: `cat tests/*.py …` → docstring line highlighted → rerun offline | So it digs through the code to find the offline switch, and runs again. |
| 5 | Editor: CLAUDE.md with the one line typing in | Now I add one line to CLAUDE.md: run the tests offline. |
| 6 | Replay of run 2: one command → `3 passed` | Same prompt. One command. Three passed. |
| 7 | Headline: "What to put in it" · list: test command · build steps · what Claude keeps getting wrong · `/init` | Put your test command, build steps and anything Claude keeps getting wrong in there. Type slash init and Claude writes the first draft for you. |
| 8 | End card: "Build an MCP server for Claude Code ↓" | Full Claude Code MCP tutorial, linked below. |

## Title / description

- Title: "One Line in CLAUDE.md Made Claude Code 3× Faster on My Repo #shorts"
- Description: series line "Claude Code in 60s, #1", the two runs' numbers and caveat, the CLAUDE.md line, link to the MCP
  video, then #ClaudeCode #AIcoding #Python.

## Build

- Terminal replays are rendered from the jsonl logs (real commands and outputs, trimmed), not re-typed by hand.
- Same layout as Decoded #1: headline 0–400 px, terminal ~1.4× at 400–1440 px, burned captions, bottom 300 px free.
- Narration: ElevenLabs "Harish – Professional", about 700 characters, loudnorm −15 LUFS.

---

# v2 plan (owner, 30 Nov: "more interesting, screen hook, real screen recording, zooms, cuts, transitions, SFX, light music")

v1 (`out/cc60_claude_md.mp4`) is kept as the fallback. What changes:

## 1. Real screen recordings instead of drawn replays

Record the real interactive Claude Code TUI in xterm (DejaVu Sans Mono, dark theme, large font) on the hidden Xvfb
display. Use ffmpeg `x11grab` at 2160 px wide so zooms stay sharp after the crop to 1080, and type through
`tmux send-keys`, so the keystrokes are real but scripted. Same isolated copy of `demo/weather-app` (no CLAUDE.md
above it).

| Take | What | Cost (API-equivalent) |
|---|---|---|
| A | no CLAUDE.md, "Run the tests and tell me if they pass." | ~$0.12 |
| B | with the one-line CLAUDE.md, same prompt | ~$0.08 |
| C | `/init` in a fresh copy: the first lines of the draft it writes | ~$0.10–0.30 |
| D | editor: typing the CLAUDE.md line (vim in the same xterm) | free |

Every number on screen (times, tool calls) comes from takes A and B, not from the v1 `-p` runs; they will differ a
little. If take A happens to go straight to the offline flag, re-take once; if it does again, say so and keep
the honest version.

## 2. Hook (first 3 s): a race

Split screen, A on top and B below, both playing from t=0 with a running timer on each. B lands "3 passed ✓" at about 8 s
while A is still on red FAILED. The first frame already shows both terminals and the timers (no title card). The
end frame cuts back to the race start, so the Short loops.

## 3. Script v2 (~105 words, ~42 s)

| t | Picture | Narration |
|---|---|---|
| 0–3 | Race split, timers running | Same prompt, same repo. The bottom one finishes in eight seconds. |
| 3–6 | Punch-in on A's red FAILED lines, buzz | The top one hits two failing tests. |
| 6–9 | Freeze, text slams "ONE LINE · CLAUDE.md" | The only difference: one line in CLAUDE.md. |
| 9–19 | A full screen, time-lapse 2×, zoom to FAILED, then whip-pan to the docstring, then the rerun | Without it, Claude runs plain pytest. My API only works on the office VPN, so the tests time out. It digs through the code for the offline switch, and runs it all again. |
| 19–25 | Vim: the line types in, zoom to the flag, key clicks | So I add one line: run the tests offline, with this flag. |
| 25–31 | B full screen, zoom on the command and then "3 passed", ding; counter "4 calls → 1" | Same prompt. One command. Three passed. |
| 31–39 | Quick cuts: three checklist pops, then take C (`/init` typing and the draft appearing) | Claude reads this file every session. Put in your test command, build steps, and the mistakes it keeps making. Or type slash init and it drafts one for you. |
| 39–42 | End card "#2: stop burning context", then hard cut to the race start (loop) | Follow for part two. |

## 4. Edit grammar

- Cuts every 2–4 s. Camera moves are eased crop/zoom (punch-in 1.0→1.6× over 0.3 s, slow push 1.3→1.45×), plus whip-pan
  transitions (xfade `slideleft` with a motion blur) between scenes.
- SFX (synthesized like `uv-in-10-minutes/screen/make_sfx.py`, no downloads): whoosh on whip-pans, a soft pop when output
  appears, a low buzz on FAILED, a bright ding on "3 passed", key clicks while typing, a short riser into the
  "ONE LINE" slam.
- Music: a light lo-fi / minimal tech bed, ~90–100 BPM, no vocals. PoYo `minimax-music-2-6`, ~$0.10. Ducked about 18 dB under the
  voice, louder in the 0.5 s gaps.
- Same layout rules: headline strip 0–400 px (it becomes the timers during the race), screen 400–1440 px, burned
  captions, bottom 300 px clear. No avatar.

## 5. Costs before any spend

Narration v2 ~620 characters (ElevenLabs, same voice), music ~$0.10, Claude takes A–C ~$0.30–0.50. Total about $1.

## v2 status (30 Nov)

Built: `out/cc60_claude_md_v2.mp4` (46.4 s, −15.3 LUFS). `make_short_v2.py` makes it from the takes in `rec/` (the `.mkv` files are untracked).
Recorded numbers: A "Worked for 22s", 4 tool calls; B "Cogitated for 6s", 1 tool call; C `/init` "Cooked for 23s" and wrote
"Always set `WEATHER_OFFLINE=1` when running tests" (`rec/CLAUDE.md.from-init`). The narration (`audio/v2/`, 680 characters, speed 1.08)
was written to those numbers. Music: PoYo bed (`audio/v2/music_bed.mp3`, untracked; ~$0.10) from 39.5 s, ducked under the voice.
Recording rig: xterm (DejaVu Sans Mono 28) attached to `tmux -L cc` on Xvfb :77, 2160×2080, recorded with ffmpeg x11grab.
The owner approved Claude Code's folder-trust prompt once.

## Hook pass (30 Nov, after v2 was scheduled)

Raw material (all real): 22 s → 6 s (recorded takes A/B), 4 tool calls → 1, and from the logged `claude -p` runs of the
same prompt: 161,920 → 63,556 tokens processed (−61%), $0.123 → $0.082 (−33%). Demand: "claude code tokens" ~604K/mo
(competition 31), "claude token usage" ~339K, "claude code token limit" +105%.

| # | Mechanism | Spoken hook | Gap | Spec | Truth | Pull |
|---|---|---|---|---|---|---|
| 1 | Question + numbers | "Did you know one line makes Claude Code three times faster, and use 60% fewer tokens?" | 2 | 2 | pass | pass |
| 2 | Mistake / stakes | "Claude Code burned almost 100,000 extra tokens because my repo was missing one file." | 2 | 2 | pass | pass |
| 3 | Transformation | "Four tool calls down to one, with a single line of text." | 1 | 2 | pass | weak |
| 4 | Contrarian | "Claude Code isn't slow. Your repo just never told it how to run the tests." | 2 | 1 | pass | pass |
| 5 | Specificity (v2 as shipped) | "Same prompt, same repo. The bottom one is done in six seconds." | 1 | 2 | pass | weak |
| 6 | Identity | "Using Claude Code without a CLAUDE.md? You're paying for it." | 1 | 0 | pass | weak |

Pick: #1 (the owner's framing, two gains people search for, opens "which line?"). #2 is the A/B alternative.
Three channels for #1: on-screen "3× FASTER · 60% FEWER TOKENS" over the race's first frame (timers running); spoken
line as above; then straight into the race. Payoff on screen: a token card in the "with" section (161,920 → 63,556,
labelled "same prompt, logged runs").
Title: "This One Line Makes Claude Code 3× Faster and Saves 60% Tokens #shorts" (vidIQ 95; current title 94).
