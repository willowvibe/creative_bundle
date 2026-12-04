# CC60 #2: Stop burning context (/clear and subagents)

Short for **Fri 4 Dec 2026, 18:30 IST** (December plan: `docs/superpowers/specs/2026-12-03-pythondecoder-december-shorts.md`),
playlist "Claude Code in 60s", related video MCP (`R6XMc_unOYA`, public Sat 5 Dec). No avatar. Same look as
CC60 #1 v2 (`videos/2026-11-30/short-cc60-claude-md/`).

## The claim to test

A finished investigation stays in Claude Code's context and gets re-read on every later turn, even for an
unrelated task. `/clear` drops it; a subagent does the reading in its own context and hands back a short answer.

## Demo (`demo/`)

- `weather-app/`: the CC60 #1 app plus a nightly job (`src/weather/nightly.py`, `api.py`) and a 1,290-line,
  ~120 KB log (`logs/nightly.log`, written by `make_log.py`, seed 7). The root cause is buried: a WARN at line 389
  says the provider renames `temp` → `temp_c` at 01:15; the job crashes at the end with `KeyError: 'temp'`.
  `CLAUDE.md` has the offline test command, so the tests aren't the story this time.
- Task 1 (investigate): "Last night's nightly job failed. Read logs/nightly.log and the code, and tell me why in
  two sentences." (Scenario C adds "Use a subagent to…".)
- Task 2 (small and unrelated): "Add a c_to_k(c) helper (Celsius to Kelvin) … with a test, and run the tests."
- `run_p.sh` runs A (keep going), B (`/clear`), C (subagent) with `claude -p`, stream-json logs in `runs/`.
  `summarise.py` prints context at the start of task 2, tokens processed, tool calls, time and cost.

## Evidence

Logged runs, 3 Dec, Claude Code 2.1.333, claude-opus-5-5, one run each (`runs/`, `demo/summarise.py`):

| | Context at start of task 2 | Task 2 cost | Whole scenario |
|---|---|---|---|
| A keep going | 34,914 | ~$0.074 | $0.218 |
| B `/clear` | 32,095 | $0.110 | $0.247 |
| C subagent | 34,153 | ~$0.076 | $0.410 |

Claude didn't read the whole log: it ran `tail -50` and a `grep`, so the investigation added only ~2.8K tokens on
top of the ~32K base (system prompt + tools). With that little in context, `/clear` made task 2 **more** expensive
(a cold cache: 7.8K tokens re-written), and the subagent doubled the investigation's cost ($0.334 vs $0.144: a
second context re-reads the files). The ~ costs assume `total_cost_usd` on a `--resume` run is cumulative
(t2 − t1); both A and C fit that.
**The planned claim ("/clear and subagents save tokens") does not hold for this demo.** Pending the owner's call on
direction.

## Hook direction (pass to finish once numbers exist)

Demand wording (vidIQ, 3 Dec): "claude code tokens" ~634K/mo (competition 31), "claude code context" ~120K/mo
(+96%, India 29%), "claude code subagents" ~75K, "claude code compact" ~38K (competition 17).
Lead with the viewer's gain in tokens/cost, like #1 ("…Saves 60% Tokens" got 1.1K views in 6 h).
Candidate shape: race split, top = kept going (context meter high, cost ticking), bottom = after `/clear`, and
the `/context` grid on screen as the payoff.

## Recording plan (after the logged runs)

Takes in the real TUI (xterm on Xvfb, tmux send-keys, x11grab 2160 px), same rig as CC60 #1 v2:
A: task 1 → task 2 in one session, then `/context`. B: task 1 → `/clear` → task 2, `/context`.
C: task 1 with a subagent → task 2, `/context`.

## Cost (quote, before any spend)

Logged `claude -p` runs ~$0.60–0.90, TUI takes ~$0.60–0.90, narration ~650 ElevenLabs characters (subscription),
music bed ~$0.10 (or reuse the CC60 #1 bed for free). About $1.30–1.90 in total.

## Status (3 Dec, paused by the owner)

- Direction (owner, option 1): "/clear cut my context 3×, the bill didn't move". Big-context runs D/E added:
  task 2 starts at 92,960 vs 32,096 tokens; task 2 cost $0.116 vs $0.120 (resumed-run cost is cumulative:
  confirmed from modelUsage cache reads, 81,597 + 140,572 = 222,169). Claude spend for the runs: $2.27.
  No real TUI takes (owner: build from the logs instead, $0 more).
- Hook pass: picked "I cut Claude Code's context from 93,000 tokens to 32,000. The bill didn't move."
  (alt: "Stop typing /clear to save tokens. On a small task it cost me 50% more.").
- Narration: `audio/narration.wav` (811 ElevenLabs chars, voice ATYMJR0SnaN1mSrsnZEi, speed 1.08; the
  ElevenLabs MCP key is invalid, so it went through the API with video-editor/.env), `words.json` (faster-whisper).
- v1 render: `out/cc60_context.mp4` (53.8 s, −15.0 LUFS, peak −1.4) from `make_short.py`. New stickers
  (token-coins, broom, context-meter, flame, robot-helper) in video-editor `icons/sticker/`.
- agy QA of v1 (3 Dec): fixed captions clipping at the edges, "costs"→"cost" applied only at 22 s, lone
  "Top:"/"Bottom:" flashes, double-highlighted words, "Next:" shown in the pause (audio onset 49.85 s, whisper said
  49.34); terminal now shows the real prompt used for the 93K runs (cat the whole log) and full traceback lines;
  "+60,864" now matches the two numbers on screen; twist (bar shrink, bill pills, SAME BILL) inside the first 2.3 s;
  rebuild card fills the 31 s gap; end hold trimmed (52.9 s); rule pill says "/clear to cut the next bill" (one
  follow-up task; a long session can differ, said in the description); softer buzz, fewer stacked SFX.
- v2: `out/cc60_context.mp4` (52.9 s, −15.1 LUFS, peak −1.4). Upload pack: `publish.yaml` (Fri 4 Dec 18:30 IST).
- **Uploaded 3 Dec** (owner's yes): https://youtube.com/shorts/Iem-zEzsvfU, scheduled **Fri 4 Dec 18:30 IST**, playlist,
  tags, English captions done. TODO after Sat 5 Dec 18:30: Related video → MCP video (R6XMc_unOYA). Final cut copied to
  `short-cc60-context.mp4`.
