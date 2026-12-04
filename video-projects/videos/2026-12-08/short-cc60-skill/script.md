# CC60 #3: your first Claude Code skill (SKILL.md)

Short for **Fri 11 Dec 2026, 18:30 IST** (December plan:
`docs/superpowers/specs/2026-12-03-pythondecoder-december-shorts.md`), playlist "Claude Code in 60s".
Related video: the MCP long (`R6XMc_unOYA`, public Sat 5 Dec). No avatar.

## The claim to test

Does a project `SKILL.md` change what Claude Code writes, when the prompt never mentions it?

## Demo (`demo/`)

- `pricing-app/`: a tiny Python pricing app (`src/pricing/cart.py`, `tests/test_cart.py`, `pyproject.toml`).
  Deliberately plain: no type hints, no Decimal, no rules anywhere in the code.
- `pricing-app/.claude/skills/pricing-house-style/SKILL.md`: one file with four house rules that are **not visible
  in the code** — (1) money is `Decimal`, never `float`; (2) round to 2 dp with `ROUND_HALF_UP`, not `round()`;
  (3) type hints + a one-line docstring; (4) validate the percent and export the function.
- The task is identical in both runs and says nothing about money, decimals, rounding or skills:
  "Add a function apply_discount(total, percent) to src/pricing/discount.py that returns the total after a
  percentage discount, and add a test for it in tests/test_discount.py. Then run the tests, and print the result of
  apply_discount(19.99, 15) so I can see the exact number."
- `run_p.sh` runs the two scenarios with `claude -p --output-format stream-json`; `check.py` scores the files
  (which rules were followed, and whether the money comes out right).

## Evidence (real runs, 3 Dec 2026)

Claude Code 2.1.333, Opus 5.5. **Two pairs of runs** (A/A2 without the skill, B/B2 with it) — the result was
identical in both pairs, so this is not one lucky run.

| | A / A2 (no skill) | B / B2 (with skill) |
|---|---|---|
| Skill invoked | no | yes, unprompted (`Skill(pricing-house-style)`) |
| House rules followed | **0 of 4** | **4 of 4** |
| Money cases wrong | **5 of 5** | **0 of 5** |
| `apply_discount(19.99, 15)` | `16.9915` | `Decimal('16.99')` |
| Other cases | `0.025`, `10.0`, `0.0`, `66.99329999999999` | `0.03`, `10.00`, `0.00`, `66.99` |
| Cost (API-equivalent) | $0.121 | $0.134 |

The money cases: `19.99 − 15%` → `16.99`; `0.05 − 50%` → `0.03` (half-up; Python's `round()` gives `0.02`);
`10.00 − 0%` → `10.00`; `10.00 − 100%` → `0.00`; `99.99 − 33%` → `66.99`.

**The skill cost 11% more per run** ($0.121 → $0.134) and bought four correct rules. Say that on screen; it is the
honest version and it is still a good trade.

Note on the float failure: `16.9915` is not a rounding bug you can blame on the model — it is float arithmetic, and
the half-cent case (`0.025` vs `0.03`) is the clearest example of money that is simply wrong.

## Footage (real TUI takes)

`demo/rec_take.sh` records the real interactive Claude Code TUI in xterm on the hidden Xvfb display `:77`
(2160×2080, x11grab at 2160 px, keys through `tmux send-keys`), same rig as CC60 #1 v2.

| Take | What | Cost |
|---|---|---|
| A | no skill: the task, plain prompt → `16.9915` | ~$0.12 |
| B | with the skill: the same prompt → Claude fires `Skill(pricing-house-style)` on its own → `16.99` | ~$0.13 |

The B take is the proof that the skill is *picked up unprompted*: the prompt never mentions it, and the TUI shows
`● Skill(pricing-house-style) → ⎿ Loaded skill` before any code is written.

## Hook direction

Demand wording to check with vidIQ before the render: "claude code skill" / "claude code skills" / "claude code
SKILL.md". Lead with the money bug, like CC60 #1 led with a time saving and #2 with tokens.

Candidate hooks (owner picks one of the top two):

1. **"Claude Got My Discount Function Wrong. One File Fixed It."** — the gap is "one file" (specific: `SKILL.md`),
   the payoff is `16.99` exact.
2. **"It Returned 16.9915. Money Doesn't Have Three Decimals."** — stakes/specificity, leads with the wrong number
   on screen in the first 1.5 s.
3. **"Claude Loaded a File I Never Asked For — And Fixed the Money."** — curiosity, but weaker for a
   search-led audience.

## Script (~120 words, 49.7 s)

The narration is `audio/narration.txt`; the captions are aligned to it by `audio/align_words.py`, so the on-screen
words are exactly the spoken words (whisper alone heard "sixteen point nine nine one five" as `16` / `.9915.`).

| t | On screen | Narration |
|---|---|---|
| 0–8.0 | Headline "A discount function"; `16.9915` struck through with a ✗ pill; a card with the three setup lines; then `16.99` in green with a ✓ pill | Claude wrote me a discount function. It returned sixteen point nine nine one five. The right answer is sixteen ninety nine. |
| 8.0–16.3 | Terminal: the real prompt, then the real `Skill(pricing-house-style) → Loaded skill` line with an "unprompted" pill | Same prompt, same repo. One extra file in the project, and Claude got it right. It even loaded that file on its own. |
| 16.3–20.7 | The float code it wrote, then the real TUI line `Result: apply_discount(19.99, 15) returns 16.9915.`, then "money with four decimals isn't money" | Without it, Claude used plain floats. Money with four decimals. |
| 20.7–23.6 | The Decimal code it wrote, then the real TUI line `apply_discount(19.99, 15) = 16.99`, then the three house rules as ✓ lines | With it, Decimal, rounded to the cent. Exact. |
| 23.6–29.7 | The SKILL.md file on screen, typing in line by line | That file is a skill. One folder, one SKILL.md. Claude picks it up when the task matches. |
| 29.7–36.5 | The three money cases side by side (NO SKILL / WITH SKILL), then `5/5` and, on "all five right", `→ 0/5`, then `0 of 4 → 4 of 4` | Five money cases. Without the skill, all five wrong. With it, all five right. |
| 36.5–44.7 | The three rules as ✓ rows, then "one file · Claude follows them every time" | So write your rules down. Decimal for money. Round half up. Type hints. One file, and Claude Code follows them every time. |
| 44.7–47.4 | The cost of the skill: `$0.121` → `$0.134`, `+11% per run`, and what it bought | It cost eleven percent more per run. |
| 47.4–49.7 | End card: MCP server, fading to black | Next: a full MCP server. |

The cost beat has its own scene because the first QA pass flagged the cost number appearing on screen with no
narration to explain it. Now the narration says it and the screen shows it at the same time.

## Cost

Four logged `claude -p` runs ≈ $0.51, two TUI takes ≈ $0.25, narration ~800 characters (subscription),
music bed reused from CC60 #1. About $0.80 in total.

## Status

- 3 Dec: evidence done (4 logged runs, stable over two pairs), two real TUI takes recorded and cropped to
  `rec/shots/`, narration and aligned word timings done, renderer done.
- Two agy QA passes done. Round 1 found: SRT cue overlaps, the loop crossfade overlapping two headlines and two
  captions, sticker/pill overlaps, "three decimals" vs the four in 16.9915, "it" vs "them", "Claude code" vs
  "Claude Code", and a mouse cursor in take A. All fixed. Round 2 found the pill/number overlap in the "with the
  file" scene, two more sticker overlaps, a scene starting ~1 s after its narration, and counters appearing before
  their narration. All fixed, plus the cost beat got its own scene and narration line.
- Third agy QA pass: running.
- NOT uploaded. `publish.yaml` is written for Fri 11 Dec 2026 18:30 IST and waits for the owner's yes.

## Hook candidates (owner picks one)

1. **"Claude Got My Discount Function Wrong. One File Fixed It."** — the gap is "one file" (concrete: a
   `SKILL.md`), the payoff is `16.99` exact. Currently used in `publish.yaml`.
2. **"It Returned 16.9915. Money Doesn't Have Four Decimals."** — leads with the wrong number on screen in the
   first 2 s.
3. **"Claude Loaded a File I Never Asked For — And Got the Money Right."** — curiosity, weaker for a search-led
   audience.

Demand wording to check with vidIQ before the upload: "claude code skill" / "claude code skills" /
"claude code SKILL.md". The tags in `publish.yaml` are already set from these.
