# agy QA log (gemini-4-hydrogen-medium via Multi-CLI)

| Stage | Finding | Verdict | Action |
|---|---|---|---|
| Script | makhana/chia/laddu in Latin script risk TTS accent | CONFIRMED | Telugu script |
| Script | పాకం implies string-stage syrup | CONFIRMED | "కొంచెం నురుగు వచ్చేదాకా" |
| Script | outline table melon seeds vs sunflower | CONFIRMED | fixed |
| Plan | sped-up raw audio chipmunks | CONFIRMED (design) | 1x audio under >1.5x shots |
| Render v1 | room speech at 3:00 | CONFIRMED | kitchen audio from clip 36 @4 s |
| Render v1 | ghosted step-2 transition 0:53 | CONFIRMED | whips -> slideleft |
| Render v1 | captions 5–10 s early | CONFIRMED (boundary bug) | sentence→chunk mapping rewrite |
| Render v1 | end card -27 LUFS | CONFIRMED (-29.6 dB) | bed +7 dB on end card |
| Render v1 | dead gaps 3:06, 3:24 | CONFIRMED | 36 at 7x, 37 tail 1.3x |
| Package | chapter 2:23–2:32 under 10 s | CONFIRMED | merged into 2:06 |
| Package | sunflower seeds not in Telugu | CONFIRMED | సన్‌ఫ్లవర్ సీడ్స్ |
| Package | title repeats, truncates | CONFIRMED | trimmed to 82 chars |
| Package | thumbnail A pick | — | owner to confirm |

Own frame review also caught: xfade chain ending early (timebase) and short segments drifting transitions (both fixed in build.py).
