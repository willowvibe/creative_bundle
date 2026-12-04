# Python Decoder · Long: Claude Code for Beginners — Your First Real Project, Start to Finish

Slot: **Sat 26 Dec 2026 18:30 IST** (owner's order, 4 Dec; December spec § Long videos, Dec–Jan). Avatar on, ~8–10 min.
Rides "claude code tutorial" / "how to use claude code" / "claude code for beginners". Follows the UPI long (19 Dec):
same CSV, so viewers arriving from it already know the data.

## The project (built for real with Claude Code 2.1.333)

**`upi-report`**: a small command-line tool on the UPI CSV from the 19 Dec video.
`uv run upi_report.py 2026-10` → that month's payments, value, average payment, change vs the month before and vs a
year before, plus `report_2026-10.png` (chart with the month highlighted). With a test file, so "it works" is checked,
not claimed. Small enough for one sitting; real enough to need planning, a test and one fix.

## Beat outline (for the owner's OK)

Numbers marked ⟨run⟩ come only from the logged real session; nothing is promised before it is run.

| # | Beat | Says | Shows |
|---|---|---|---|
| 1 | **Hook** (0:00–0:30) | "I didn't write a line of this tool. Five prompts, about three minutes of Claude's time, $1.65 — and 36 tests that pass. By the end you'll know exactly how." (rehearsal numbers; final pass replaces them) | The finished tool running: `uv run upi_report.py 2026-10` → report + chart; a counter strip ⟨prompts · minutes · cost⟩ |
| 2 | **Problem** (0:30–1:10) | Chat AIs give you code to copy-paste; you still create files, run it, paste errors back. Claude Code works *inside your project folder*: it reads files, runs commands, edits code, and asks before it does. | Split screen: chat copy-paste loop vs Claude Code in a terminal (diagram) |
| 3 | **Setup** (1:10–2:10) | Install (one command), open the project folder, `claude`, sign in. What a session looks like; what each permission prompt means. | Real terminal: install + first launch (real TUI recording) |
| 4 | **Step 1: CLAUDE.md** (2:10–3:00) | `/init` writes a file of project rules Claude reads every time. Add two lines of your own (use uv; money in rupees, 2 decimals). Link: CC60 #1. | `/init` running; the CLAUDE.md it wrote; our two lines |
| 5 | **Step 2: plan before code** (3:00–4:15) | Plan mode: describe the tool in plain English, Claude proposes a plan and touches nothing. Read it, change one thing, approve. | Real plan output; the one edit we make |
| 6 | **Step 3: it builds** (4:15–5:45) | Claude creates the file, runs it for 2026-10, checks its own numbers against the CSV and tries bad inputs. You approve each command; one complex command is blocked by the permission check and Claude splits it. | Real session, sped up with a labelled timer; diffs as they land |
| 7 | **Step 4: test it** (5:45–6:45) | Ask for tests; it writes them and runs them. ⟨run: what failed and why⟩. "Green tests are the proof, not the AI saying 'done'." | `pytest` output from the session |
| 8 | **The catch** (6:45–7:45) | Every number was right — but money moved printed `3,152,929.46`, the American way; in India we write `31,52,929.46`, and it said Rs where CLAUDE.md says ₹. Only reading the output catches it. One prompt: it adds an `indian()` formatter + 12 tests. You review; it's your code. | The diff with the mistake highlighted, then the fix |
| 9 | **Result + cost** (7:45–8:30) | The finished tool, the three numbers, and what it cost as Claude Code reported it. | Final run, files created, ⟨cost⟩ |
| 10 | **Close** (8:30–9:00) | Habits: CLAUDE.md, plan first, test, read the diff. Next: Polars vs pandas vs DuckDB (2 Jan). | Recap card; end screen |

Notes: beginners' pace like the UPI long; every Claude message on screen is from the real session (TUI recording
+ stream-json log), never typed by hand. Avatar corner stays clear. No laptop-run justifications.

## Cost quote (needs the owner's yes before any run)

Real Claude Code sessions, Sonnet 5.5 (what a beginner gets by default), API-equivalent as Claude Code reports:

| Run | What | Estimate |
|---|---|---|
| Rehearsal | one full pass to find the real hook numbers and the real mistake | ~$1.00–1.50 |
| Final recorded pass | the session shown in the video (TUI recording + log) | ~$1.00–1.50 |
| Retakes | setup / plan-mode beats re-recorded if a take is unusable | ~$0.50–1.00 |
| **Total** | | **~$2.50–4.00, cap $5** (I re-quote before going past it) |

Basis: this channel's logged runs — EP3 MCP session $0.53, shop-DB session $0.38, CC60 #3 four runs $0.51 + two TUI
takes $0.25; a multi-step build with tests is a few of those. Narration ≈ 6,000–7,000 ElevenLabs characters (quoted
separately before generation).

## Rehearsal (4 Dec, owner's yes; logs `runs/rehearsal/`, runner `runs/claude_step.sh`)

Real `claude -p` turns (Sonnet 5.5, Claude Code 2.1.333, project settings only, no MCP), chained with `--continue`,
in a fresh folder holding only `data/upi_monthly.csv`:

| Step | Prompt | Result | Cost | Claude time |
|---|---|---|---|---|
| 01 | `/init` | CLAUDE.md: data, units, pre-launch zeros, avg = value_cr / volume_mn × 10 (checked: ₹1,260 for 2026-11) | $0.165 | 20 s |
| — | we add 2 house rules (uv only; counts in crore, money in ₹ crore, 2 decimals) | | | |
| 02 | plan mode: the tool in plain English | plan, no files touched; **said "payments (millions)", against our crore rule** → our one change | $0.209 | 22 s |
| 03 | "plan good, one change: crore. Build it, run 2026-10" | 108-line `upi_report.py`; numbers verified against the CSV; edge cases; .gitignore; one Bash command blocked by the permission check → split | $0.329 | 52 s |
| 04 | "add tests with pytest, run them" | 24 tests pass (re-run by us: 24 passed) | $0.432 | 41 s |
| 05 | "I read the output: 3,152,929.46 → 31,52,929.46, and ₹ not Rs" | `indian()` formatter, ₹ labels, 12 new tests → 36 pass (re-run by us) | $0.510 | 34 s |
| | **Total** | **5 prompts, $1.645, 2.8 min of Claude time** | | |

Independent check (our code on the CSV): 2026-10 = 2,546.67 crore payments, ₹31,52,929.46 crore, avg ₹1,238.06;
vs 2026-09 +5.8% / +7.3% / +1.4%; vs 2025-10 +23.0% / +15.6% / −6.0%. All match the tool.
Not true, so not claimed: "it hit a bug and fixed it" (the code ran first time; the only error was a permission block).

Final pass: the same five prompts as a real interactive TUI take (CC60 #3 rig: xterm on Xvfb, x11grab, keys via
tmux), so plan-mode approval and permission prompts are on screen; ≈ $1.65 more → ≈ $3.30 total, under the $5 cap.

## Final recorded take (4 Dec, owner's yes) — `rec/ccb_take.mkv` (1920×1080, 17:07 raw), `rec/events.log`

Real interactive Claude Code 2.1.333 TUI, Sonnet 5.5, `--permission-mode default` (manual mode: every edit and command
asks), Read/Glob/Grep pre-allowed, project settings only, no MCP. Rig `rec/tui.sh` (own Xvfb :78, x11grab, keys via
tmux) + `rec/approve.sh` (answers "1. Yes" to each prompt). Fresh folder with only the CSV.

| Beat | What happened on camera |
|---|---|
| `/init` | real prompt "Do you want to create CLAUDE.md?" → Yes; CLAUDE.md written |
| house rules | exit, `cat >> CLAUDE.md <<'EOF'` in the shell, `tail` shows them, relaunch (first try lost the dash lines: tmux flag bug, redone — cut it) |
| plan mode | Shift+Tab ×2 → plan; plan already used crore **and** Indian grouping (so the rehearsal's "millions" and "3,152,929" catches did not recur); our one change via "Tell Claude what to change": chart the last 24 months; approve "Yes, manually approve edits" |
| build | 7 real permission prompts (create file, commands, edits); Claude reports the 2016-05 chart crashed at first (pre-launch month filtered out) and fixed it; flags its own plan estimate ₹1,238.04 vs computed ₹1,238.06 |
| tests | "Do you want to create test_upi_report.py?" → 32 tests, all pass |
| finish | `/exit`; `uv run upi_report.py 2026-10` and `pytest -q` → **32 passed** in the plain terminal |

**Cut from the edit:** the `/cost` screen (shows the account's subscription usage, ~4 s; see events.log) and the
house-rules first try. `rec/discarded/take0_auto_mode.mkv` = first try in auto mode (no prompts), not used.

Numbers on screen = our independent check: 2,546.67 crore, ₹31,52,929.46 crore, ₹1,238.06; +5.81% / +23.02%,
+7.34% / +15.59%, +1.44% / −6.04%.

Cost (Claude Code session summaries, `costUSD`): final take $0.071 (/init) + $0.343 (plan, build, tests) = **$0.41**;
discarded auto-mode take $0.161; rehearsal $1.645 → **$2.22 total**, under the $5 cap.

Story changes vs the outline (truth from the take): the catch is now "read the plan / check the numbers" + the 2016-05
chart fix Claude reported, not the Indian-format bug (it got that right this time). Hook numbers come from this take:
4 prompts to Claude (/init, plan, one change, tests), 32 tests, ≈$0.41.

## Status

- 4 Dec: outline OK'd; rehearsal ($1.645) and final TUI take ($0.41) done. Owner chose: main take + a "same prompts,
  different result" beat from the rehearsal logs (3,152,929.46 → 31,52,929.46, one prompt, $0.51).
- 2016-05 crash verified in the take's transcript: `ValueError: list.index(x): x not in list` in `draw_chart`
  (`hi = months.index(month)`), then fixed by Claude.
- Narration `audio/narration.txt`: 4,563 characters (~5:25 at speed 1.0); waits for the owner's yes on the quote.
- 4 Dec: narration generated (owner's yes): 4,563 ElevenLabs chars, one take, speed 1.0 → 5:11.5; compressor + loudnorm
  → `audio/narration.wav` −16.3 LUFS. Word timings `audio/align_words.py` (medium.en, pause chunks, < 0.03 s words
  dropped) → 845 words; Whisper still invented ~24 words ("see you today's", "watching and I'll", "a great", "end.")
  and one "23% on September" in an 8 s window; wide windows confirmed the audio says the script ("23% on last
  year"). Kept only words that align to narration.txt + spelling fixes → `audio/words.json` (819 words; raw kept as
  `words_whisper_raw.json`).
- agy QA pass 1 (v1, 5:27, −16.5 LUFS) must-fixes applied: chart moved clear of the avatar; menu cards wait for the
  big section card and are opaque; speed pill moved top-right, callouts in a lower-third strip; tofu ✓ removed and
  the duplicate "All match" bubble dropped; plan footage now shows Edge cases/Verification on "it lists the edge
  cases"; captions ("It can read", "You'll also see", "2026,", 6%/23%). **Working-time claim verified**: Claude Code's
  own on-screen timers in the take = Brewed 11 s (/init) + ~29 s (plan turn, prompt → approval menu) + Baked 1 m 2 s
  (change + build) + Worked 23 s (tests) ≈ 2 min 5 s → narration "under three minutes" holds; card now "≈ 2 min".
  (Wall-clock turns were 12.5 min because they include my approval waits.) Kept: spoken "3,152,000" / "31,52,000"
  in captions (matches the audio's rounded wording); recording flags shown, with a note "you just type: claude".
- agy QA pass 2 (v2): all pass-1 fixes verified. Applied: diagram nodes raised clear of the avatar; /init callout moved
  to the top; tests footage now cuts to the real `32 passed` output (rec 1019.3 s) when the "32 passed" pill appears;
  chart shown from "and it prints"; "My change" card held 1.3 s longer. Not changed: the avatar sprite's straight
  shoulder crop (same sprite in every channel video; a channel-wide change, not this cut's). → v3 render.
- v3 final: `out/ccb_v3.mp4` = `claude-code-beginners.mp4`, 5:27.5, −16.5 LUFS, peak −3.4 dBFS; captions `out/ccb.en.srt`
  (129 cues). Spend: Claude $2.22 (rehearsal $1.645 + final take $0.41 + discarded auto-mode take $0.16), ElevenLabs
  4,563 chars. NOT uploaded; no publish.yaml or thumbnail yet.
