# agy script review v1, 2026-12-02

Multi-CLI Ask-Antigravity (`gemini-4-hydrogen-high`), read-only, run after Sarvam. Verdict: **fix**. Claude checked
every finding against the script, `tally_table.md` and `research.md`.

| Scene | Finding | Sev | Checked | Done |
|---|---|---|---|---|
| 1 | Hook is 32 words, so "₹15" lands after about 10 s | high | CONFIRMED | cut to 23 words; beats re-timed after the voice |
| 2 | A beat showed "12 పైసలు?" as a spoiler, and "చివర్లో" was wrong because the reveal is mid-video | high | CONFIRMED | beat now "ఆకుకి ఎంత?"; line now "కాసేపట్లో" |
| 7 | Plucker maths left out the 4.3 kg leaf ratio; the tea company's ₹0.35 was never introduced | high | CONFIRMED | ratio spoken and on a beat, in the calc expr too; row and line added for ₹0.35 |
| 10 | "₹67,000" spoken but ₹66,840 shown; 5 AM / 9 PM / 16 h not on screen | high | CONFIRMED | beats "≈ ₹67,000 · అంచనా" and "5 AM – 9 PM · 16 గంటలు" |
| 6 | Mill's 8 paise never spoken | med | CONFIRMED | line added, plus a beat for the 10 kg recovery (improvement 4) |
| 13 | Numbers spoken with no card, and a repeat of the scene 9 recap | med | CONFIRMED | cut to a one-line answer with a top-band beat |
| 5–10 | Lines with no verb | med | CONFIRMED | verbs added |
| 12 | "every time milk rises, chai rises" is stronger than the source | med | CONFIRMED | now "పెంచాల్సి వస్తది" |
| 8 | Repeats the 12 paise; "5×" not on screen | low | CONFIRMED | rewritten; "5×" beat added |
| 11 | ₹279 called "the same money"; the "1 hour of rush" claim has no source | low | CONFIRMED | now "దాదాపు"; rush line cut |
| 3 | "75 పైసలు దాకా" is stronger than the low-end estimate | low | CONFIRMED | now "దాదాపు … ఇస్తాయని అంచనా" |

Improvements:
- Applied #4 (sugar bridge) and #5 (forward-looking close).
- #1 (hook + leaf tease in scene 1) is partly applied: the hook is shorter, and the tease stays in scene 2.
- #2 and #3 are for the owner. #2: one icon per item instead of combined columns; 10 columns is the waterfall's limit. #3: tie the milk hike back to the farmer.
- Not applied: phonetic `pronunciations:` for English words. We test them on a 1-line ElevenLabs sample before buying the voice.

Result: 397 words. At the owner voice's ~104 words/min on the Shorts that is ≈ 3:50; at the tiffin long's 88/min it is ≈ 4:30.
Waterfall frame checked: `chart_check.py` passes, and the 16:9 render shows 10 labelled icon columns with exact paise.
