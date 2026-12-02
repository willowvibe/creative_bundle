# agy QA of v9 (`ap-food-short-share.mp4`): issues, improvements, anti-slop, 2026-12-01

Run through Multi-CLI Ask-Antigravity (`gemini-4-hydrogen-high`), read-only, on a scratch copy, with the script,
`.te.srt`, `research.md` and the 2026-11-30 review attached. Verdict: **fix**. Claude then checked the findings on
frames (0.5, 2, 3.5, 13.5, 14.5, 16.5, 17.5, 21.6, 23.3, 24.6, 24.9, 25.4, 25.8, 38.3, 40, 44.5, 49.5 s) and with
`silencedetect` (−32 dB, 0.12 s; the music bed makes it noisy, so the speech onsets are approximate).

## Basic issues (fix before upload)

| Where | Finding | Sev | Checked |
|---|---|---|---|
| 24.65–25.65 s | Card 7 (Bhimavaram prawns) and SRT cue 10 arrive about 0.9 s early, while "ఇంకో GI" (Bandar) is still being spoken, so the non-GI prawns are seen on the word "GI" | high | CONFIRMED: card 7 is up at 24.9 s; the pause is 25.19–25.65 s |
| 38.06 s | Card 10 Araku is about 0.6 s late (from the earlier review, still present) | high | CONFIRMED earlier; unchanged |
| 13.27 s | Card 3 mango is about 0.4 s late (still present) | med | CONFIRMED earlier; unchanged |
| 21.2 s, 33.24–38.65 s, 6.9–13.7 s | SRT cues start early, in silence, or linger into the next dish (cues 4, 5, 8, 9, 13, 14). Cue 12 is "GI." alone; cue 1/2 breaks after "ఒక్కో" | med | Cue text and times CONFIRMED in the SRT; the onsets are approximate |
| 33.3–38.7 s | Kaja photo: catering tray, "KAKINADA KAJA" placard, small red watermark | med | CONFIRMED earlier |
| 23.3 s | **The Bandar laddu photo looks like oranges/sweet lime**: a smooth, shiny, pitted skin, not crumbly tokkudu laddu. agy missed this | med | Seen in frame; **owner to judge** |
| 16.4–19 s | Rayalaseema fill skips Sri Sathya Sai, Annamayya and Chittoor; only part of the region lights up | low | CONFIRMED (16.5 / 17.5 s frames) |
| 0–4.5 s | Bare map: no food on screen until about 1.3 s, then an empty map again from about 2.6 to 4.5 s | low | CONFIRMED (0.5 / 3.5 s frames) |
| 43.5–50 s | The map is static for about 6.5 s; the voice ends at about 48.6 s, then a hard cut at 50.0 s | low | CONFIRMED (44.5 / 49.5 s identical) |
| cue 15 / voice | "6 కి" → "ఆరింటికి" | low | wording: Sarvam first |

## Why it reads generic (agy's "slop signals", Claude agrees unless noted)

1. It opens on an empty GIS map. Top food Shorts open on moving, appetising food at 0.0 s.
2. The same beat ×10: "<place> అంటే <dish>, GI" with the same card, the same zoom and the same pop, like a CSV
   pushed through a template.
3. "GI" is said 7 times and there is no local texture: no shop names, no pairings, no opinion. It reads like a GK
   table, not someone from Andhra talking about food.
4. The photos are clinical and inconsistent: a catering tray, raw coffee cherries, flash plates. Claude adds that
   the "laddu" looks like oranges.
5. Photos are masked into tiny district polygons; on a phone they are unreadable smudges (visible at 13.5–25 s).
6. The end is a static map with a stock CTA, and nothing pulls a rewatch or a comment debate.

## Improvements: owner decides (agy's rank, impact/effort)

1. **Real food hook at 0 s**: 3 fast cuts (chilli, fish curry, syrupy kaja) under the title, then the map; cut the
   bare-map gap. Hook suggestion: "ఆంధ్రలో 28 జిల్లాలు — మీ ఊరి ఫేమస్ ఫుడ్ ఇందులో ఉందా?" (high/small)
2. **Insider lines instead of the GI checklist**: keep GI as a badge only; add "కోటయ్య కాజా", ragi sangati +
   "నాటుకోడి పులుసు", a Nellore-vs-Bhimavaram rivalry beat. Suggestions: "కాకినాడ అంటే కోటయ్య కాజా — 1891 నుంచి అదే
   పాకం!", "రాయలసీమలో వేడి రాగి సంగటికి నాటుకోడి పులుసు పడాల్సిందే!". Needs Sarvam, new voice (about ₹/$0.05) (high/medium)
3. **Timing + SRT clean-up**: put the cards and cues on the word onsets, merge cue 12, trim the 1.4 s tail (high/small)
4. **Better photos + card motion**: a clean glossy kaja, an Araku cup or beans, a real tokkudu laddu; a slow 4% push
   inside each card; one warm grade (medium/medium)
5. **Map fills**: flat colour (gold = GI, terracotta = known-for) plus a round food pin, not photo masks; complete
   Rayalaseema (medium/medium)
6. **Ending**: a recap of all 10 pins, "మిగతా 18 జిల్లాలు ఇంకా ఖాళీ! మీ జిల్లా ఫుడ్ కామెంట్ చేయండి", a Telangana
   silhouette flash on the last line (medium/small)
7. **Audio variety**: a stamp SFX for GI cards vs a soft pop; a percussion fill between regions (low/medium)

Claude's note: items 1, 2, 5 and 6 are the ones that most change the "template" feel. 1, 3 and 6 are cheap.
2 re-buys the voice. 5 is engine work in `ve`'s map scene.
