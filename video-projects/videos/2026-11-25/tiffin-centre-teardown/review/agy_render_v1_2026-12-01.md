# agy render review — rebuild v1 (2026-12-01)

Job `tiffin-short-v1`, 4:02, −14.0 LUFS, voice $0.249. `gemini-4-hydrogen-high` via Multi-CLI on a 720p copy + script,
SRT, research. My own frame pass first found: hook beats early, 240-plates dot never shown, scene 9 tags on the ₹1.13 L
label, scene 10 "/ month" labels overlapping, scene 8 stamp on the last word (passed to agy as known).

| # | Where | Finding | Check | Action |
|---|---|---|---|---|
| 1 | SRT | one-word cues at sentence ends sitting in silence | CONFIRMED: 9 one-word cues of 87; silencedetect 28.74–29.24 s under "చూద్దాం." (28.58–29.33) | engine caption fix (orphan merge), v3 |
| 2 | 0:39 | donut wastage slice ~0.8 s early; centre total ₹14.06 locks ~6 s before spoken | plausible (centre counts with slices by design) | not changed; listed for owner |
| 3 | 0:50 | lentils clip looks like coffee beans | wrong per source (Pexels 3967206 "scooping lentils"); low | kept |
| 4 | 1:49 | waterfall "Other" cued on కాదు | CONFIRMED, deliberate (no spoken word for other costs) | kept |
| 5 | 1:57 | "Our centre" dot shown at start | CONFIRMED; same dot hid the 240 dot (dots are one moving marker) | removed (v2) |
| 6 | 2:04 | "Fixed costs −₹3,868" label doubled with the auto value; dot covers −₹4,000 tick | CONFIRMED (QA text_overflow too) | label "Fixed costs", y_range −4,500 (v3) |
| 7 | 2:15 | "Sales −20%" tag covers x-axis 300 | CONFIRMED | tags to top_band (v3) |
| 8 | 2:25 | scene 8 first bar + calc card before "సిలిండర్" | bar: by design (extruded first bar opens by 0.4 s); calc: CONFIRMED (no cue → stagger) | calc dropped, bars carry the values (v3) |
| 9 | 2:43 | ₹1.13 L bar ~3 s before spoken figure | cue is "30" (30 రోజులు), as written | kept |
| 10 | 3:20 | Hyderabad bar early; counter keeps only ₹16,500 | bar by design (as 8); counter shows end value + sub "+₹4,500" | kept |
| 11 | 3:36 | end-card headline shown 17 s before the question | CONFIRMED, same end-card pattern as Swiggy | improvement for owner |

QA (engine): cues PASS, sentence cuts PASS; text_overflow scene 7 (fixed v3); composition FAIL is the GPU probe
message (environment, not the video); duration target lowered to 245 s.

Also: scene 8 stamp cue ధరే prefix-matched "ధర" three times (QA advisory) → cue అసలు (v3). v2 (hook beats, dot
order, scene 9/10 labels) rendered but superseded by v3 before review.

Improvements agy suggested (for the owner, not applied): 0.3 s breath before the first word; grade the food-court
shot warmer; pulse the Rent step on "అద్దె అనుకున్నంత పెద్దది కాదు"; slide a marker 300 → 240 with −20%/−40% guides;
split the end card (recap first, question at 3:53).

## v3 → v6 (2026-12-01, $0 each)

| Version | Change | agy |
|---|---|---|
| v3 | engine caption fix (one-word orphan cues merged; 87 → 79 cues, 0 one-word; video-editor tests 29 pass), scene 7 short labels + extra point at 240, scene 8 calc dropped + stamp cue అసలు | not sent (my frame pass: 240 label on break-even label, tags on axis title) |
| v4 | scene 7 y headroom, tags below the chart | 6/6 fixes landed; fix: fixed-cost dot on −₹4,500 tick (CONFIRMED), "Cylinder +" wrap (CONFIRMED); idea applied: Bengaluru bar cue on "₹2.35" |
| v5 | y floor −₹6,000, label "LPG +₹100", cue "₹2.35" | 3/3 landed; medium: line crosses "Fixed costs −₹3,868" label (CONFIRMED, since v1); low: plinth border behind bar labels (engine style, kept) |
| v6 | fixed-cost dot removed; "Fixed costs −₹3,868 a day" as a tag | **pass**; low: music bed ends at −43 dB without a fade (kept) |

Final = v6: 4:02 (242.0 s), −14.0 LUFS, −4.3 dBTP, QA all PASS except `cost` (estimate = spend, $0.25) and a
`text_overflow` box estimate on scene 7's "240 plates" label (frames show no clipping).
