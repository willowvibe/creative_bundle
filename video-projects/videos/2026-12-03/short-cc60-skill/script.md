# CC60 #3: Your first Claude Code skill in 60 s

Short for **Fri 11 Dec 2026, 18:30 IST** (December plan: `docs/superpowers/specs/2026-12-03-pythondecoder-december-shorts.md`).
Same look and pipeline as CC60 #2 (`../short-cc60-context/`): logged `claude -p` runs → build from the logs.

## Demo (`demo/`)

- `weather-app/`: CC60 #1/#2 app with a Helpers table in README.md; tests pass.
- `skill/add-helper/SKILL.md`: 12 lines, 5 house rules (type hints + doctest, round to 1 dp, a test with a negative
  value, README row, run pytest with `--doctest-modules`).
- Prompt (never names the skill): "Add an f_to_c(f) helper (Fahrenheit to Celsius) to the weather package."
- `run_p.sh A1 A2 B1 B2` (`WORK=<scratch dir>`): A = no skill, B = skill in `.claude/skills/`. `score.py` scores
  each result against the 5 rules and reads the log for a Skill tool call → `runs/<id>.score.json`.

## Evidence

Logged runs, 3 Dec, Claude Code 2.1.333, claude-opus-5-5, same prompt, fresh copy each (`runs/`, `demo/score.py`):

| Run | Skill | Rules followed | Skill tool called | `f_to_c(100)` | Turns | Time | Cost |
|---|---|---|---|---|---|---|---|
| A1 | no | 1/5 (README row) | no | 37.77777777777778 | 4 | 17.0 s | $0.130 |
| A2 | no | 2/5 (README row, negative test) | no | 37.77777777777778 | 4 | 28.6 s | $0.131 |
| B1 | yes | 5/5 | yes (prompt never names it) | 37.8 | 9 | 32.7 s | $0.157 |
| B2 | yes | 5/5 | yes | 37.8 | 9 | 36.4 s | $0.167 |

Without the skill Claude does a sensible job (typed function, a test, README row, runs the CLAUDE.md test
command) but can't know the house rules: no doctest, no rounding, `pytest` without `--doctest-modules`.
With the skill both runs called the Skill tool unprompted and ran exactly the skill's test command
(`5 passed in 0.25s`). The skill costs ~$0.03 more per task (more turns). Claude spend: $0.585, plus an A2 run cut
off by the owner's pause (a few cents).

## Hook pass (owner picks)

1. "Claude Code ignored 4 of my 5 team rules. 12 lines of Markdown fixed it, and I never asked."
   Muted first 2.5 s: split race, top `1/5 ✗✗✗✗` red, bottom `5/5 ✓✓✓✓✓` green, pill "12-line SKILL.md".
2. "Same prompt. Same Claude. 37.7777… vs 37.8. The difference is one file."
   Muted first 2.5 s: the two `f_to_c(100)` outputs side by side, then the SKILL.md file slides in.

Title ideas: "Your First Claude Code Skill: 1/5 → 5/5 in 12 Lines" · "Claude Code Skills in 60 Seconds (Real Before/After)".
Demand wording to check in vidIQ before the pick: "claude code skills", "claude skills", "SKILL.md".

## Next

Owner picks the hook → narration (~700 ElevenLabs chars, API via video-editor/.env) → `make_short.py` adapted from
CC60 #2, built from the logs ($0) → agy QA → upload pack for Fri 11 Dec 18:30 IST (upload only on the owner's yes).

## Status: parked (3 Dec, owner)

CC60 #3 is the `videos/2026-12-08/short-cc60-skill/` build (discount function, float vs Decimal). This weather-app
version is parked in the December plan's swap pool as a second, independent proof that skills load unprompted
(e.g. a later "skills vs CLAUDE.md" Short). The owner picked hook 1 for this version before the duplicate was found;
narration not generated.
