# agy second QA — research/model, calcs, revised script (2026-11-30)

Multi-CLI Ask-Antigravity, gemini-4-hydrogen-high, read-only. It confirmed the 5 earlier fixes landed and
quoted the current scene 7. Verdict: fix. Checked by Claude:

| Scene | Finding | Sev | Checked | Done |
|---|---|---|---|---|
| 9 | "ఆ ₹63తోనే" expands to "రూపాయలుతోనే" (ungrammatical) | high | CONFIRMED (only glued token in the script) | → "ఆ అరవై మూడు రూపాయలతోనే" |
| 4 | calc rows sum to 350.58, tally 351 (GST row rounded, fee kept paise) | med | CONFIRMED | GST row 14.45; spoken "సుమారు ₹14" |
| 5 | row 1 "₹14 + ₹17.58 + ₹30" = 61.58 but −62 | med | CONFIRMED | expr "₹14.45 + ₹17.58 + ₹30" = 62.03 |
| 5 | row 3 "₹63.58 × 0.18" under a row showing −64 | low | accurate (289 × 0.22 = 63.58) | kept |
| 7, 8 | estimates said as fact: rider ₹50, parcel ₹14, ₹55/plate | med | CONFIRMED (F14 etc. are estimates) | "సుమారు" added; waterfall "రైడర్ (అంచనా)" |
| research | F3 "verify notification text"; F5, F16 no citation; F13 undated; F10/F12 only check date | low | CONFIRMED | **open**: firm up before upload |

Sarvam delta read of the changed lines: `narration_check_delta_2026-11-30.md` (11/14 flagged out of
context; applied scene 7 split into two sentences, "ఆపరేటింగ్ లాభం", "యజమాని లాభం", "₹24 మాత్రమే").
