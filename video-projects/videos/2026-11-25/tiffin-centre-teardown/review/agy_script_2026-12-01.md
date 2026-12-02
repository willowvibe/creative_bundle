# agy script QA — 3–5 min rebuild (2026-12-01)

Model `gemini-4-hydrogen-high` via Multi-CLI, after Sarvam (0 flagged, 66 sentences). Verdict: fix (10 issues).
Each checked against `script.md`, `research.md`, `tally.py --cities`.

| # | Scene | Finding | Check | Applied |
|---|---|---|---|---|
| 1 | 3 | cue చట్నీ spoken twice | CONFIRMED | cue → సాంబార్ |
| 2 | 4 | 19 kg / 250 sq ft spoken, not on screen | CONFIRMED | in calc labels |
| 3 | 5 | ₹29,000 + 2 × ₹14,000 spoken, card showed ₹57,000 | CONFIRMED | two rows: master −967, helpers −933 |
| 4 | 7 | ₹3,868 also includes power + licences | CONFIRMED (1,232+583+1,900+150+3) | narration names them |
| 5 | 7 | ₹3,868 / 240 not labelled on the line | CONFIRMED | dot at x=0 "Fixed costs −₹3,868", "240 plates ≈ ₹2,240" (152 already under the mark) |
| 6 | 9 | "30 days" not on screen; ₹0.29 L notation | 30: CONFIRMED; L units kept (one unit per chart, slab maths) | label "Month kept (30 days)" |
| 7 | 10 | Bengaluru rent is lower (₹15,000 vs ₹17,500), only wages higher | CONFIRMED (research.md L79) | "అక్కడ జీతాలు ఎక్కువ" |
| 8 | 10 | ~₹400/day and ₹4,500 not on screen; cue పదిహేను not in text | CONFIRMED | tag "Costs +₹400 a day", counter sub "+₹4,500 sales a day", పదిహేను written in words |
| 9 | 10 | verbless "₹2.35 లక్షలు. దాదాపు రెట్టింపు." and unclear base | CONFIRMED | "నెలకి మిగిలేది … హైదరాబాద్‌కి దాదాపు రెట్టింపు" |
| 10 | 11 | ₹12,000 / ₹3,764 / 12 spoken, not on end card; cue trailing period | numbers CONFIRMED; period is deliberate (Swiggy end card works with it) | counter beat "₹12,000 → ₹3,764"; "12 గంటలు" → "సొంత కష్టం" |

After fixes: `chart_check.py` all ok; Sarvam rerun 0 flagged (67 sentences).
