# agy engagement / text-animation suggestions (2026-11-30, v3)

Punchlines: 3:07 "రైడర్ కంటే తక్కువ. ప్రభుత్వం కంటే తక్కువ." · 4:17 "యజమానికి ₹24 కాదు — ఐదు రూపాయల నష్టం." ·
4:41 "ఆర్డర్లలో అరవై శాతం యాప్ … లాభంలో … ఇరవై ఎనిమిది శాతమే."

| # | Where | On words | On screen / animation | Engine today? |
|---|---|---|---|---|
| 1 | 0:22 sc 2 | ప్రతి సెకనుకి మూడు … హైదరాబాద్ నుంచే | sub-line lit in 3 parts: సెకనుకి 3 · #1 · 10 ఏళ్లు · హైదరాబాద్ 18% | timed `hook.beats` overlay (seconds, not cues) |
| 2 | 4:17 sc 12 | ₹24 కాదు — ఐదు రూపాయల నష్టం | strike ₹24, counter ₹24 → −₹5, "నష్టం" stamp | needs engine (strike/stamp) |
| 3 | 3:26 sc 9 | మన ఆర్డర్‌పై సుమారు ₹12 … ముక్కలైపోతుంది | "≈ ₹12 మాత్రమే", then ₹351 split bar | beats overlay for text; bar needs engine |
| 4 | 3:07 sc 8 | రైడర్ కంటే తక్కువ … | bracket ₹24 < ₹50, then ₹24 < ₹31 | needs engine |
| 5 | 2:17 sc 7 | అద్దె, జీతాలు, కరెంట్ … నాలుగు లక్షల… | pills అద్దె · జీతాలు · కరెంట్ → ₹4.15 లక్షలు/నెల + అంచనా | beats overlay |
| 6 | 4:41 sc 13 | ఆర్డర్లలో అరవై శాతం … | dim bullets 1–3, highlight 60% / 28%, 2-row bar | needs engine (sequence dim) |
| 7 | 3:14 sc 9 | ఆ అరవై మూడు రూపాయలతోనే … | tags యాప్ · సపోర్ట్ · ఆఫర్లు · ప్రకటనలు under "₹63 లోపే" | beats overlay |
| 8 | 0:31 sc 2 | ₹40 కూపన్ … తలకిందులు | pill "₹40 కూపన్ · చివర్లో" | beats overlay |
| 9 | 1:09 sc 4 | 2023లో ఈ ఫీజు కేవలం ₹2 | callout ₹2 → ₹17.58 (replaces clipped label text) | beats overlay (counter needs engine) |
| 10 | 5:00 sc 14 | ఇవి మా అంచనాలు | "అంచనా" stamp, then "తర్వాత: తెలంగాణ ఫుడ్" (top 40%) | beats overlay |

Engine facts (research rptqj): `hook:` beats work on any scene (timed in seconds, ≤ 4 beats, ≤ 12 s); `callouts:` are
map-only; `labels:` composite-compare only; no `stamps:`/`emphasis:`; big_stat sub can't reveal in parts; sequence
doesn't dim earlier items.
