---
title: టిఫిన్ సెంటర్ నిజంగా ఎంత మిగులుతుంది?
aspect_ratio: "16:9"
voice: elevenlabs:ATYMJR0SnaN1mSrsnZEi
voice_model: eleven_v4
voice_language: te
voice_pace: 1.0
narration_mode: per_scene
design: cream_editorial
target_seconds: 245   # 3–5 min rebuild (owner, 2026-12-01); 8:22 cut kept as script_v1_8min.md
music_mood: warm light indian morning, soft mridangam, unobtrusive
reuse_threshold: 0.30
ai_label: AI చిత్రం
captions: {mode: sidecar}
progress: ["Sales", "Costs", "Kept"]
pronunciations:
  "₹12,000": పన్నెండు వేల రూపాయలు
  "₹14.06": పద్నాలుగు రూపాయల ఆరు పైసలు
  "₹4,218": నాలుగు వేల రెండు వందల పద్దెనిమిది రూపాయలు
  "₹3,081": మూడు వేల ఎనభై ఒక్క రూపాయలు
  "₹1,232": వెయ్యి రెండు వందల ముప్పై రెండు రూపాయలు
  "₹17,500": పదిహేడు వేల ఐదు వందల రూపాయలు
  "₹583": ఐదు వందల ఎనభై మూడు రూపాయలు
  "₹29,000": ఇరవై తొమ్మిది వేల రూపాయలు
  "₹14,000": పద్నాలుగు వేల రూపాయలు
  "₹1,900": వెయ్యి తొమ్మిది వందల రూపాయలు
  "₹303": మూడు వందల మూడు రూపాయలు
  "₹3,764": మూడు వేల ఏడు వందల అరవై నాలుగు రూపాయలు
  "₹3,868": మూడు వేల ఎనిమిది వందల అరవై ఎనిమిది రూపాయలు
  "₹2,240": రెండు వేల రెండు వందల నలభై రూపాయలు
  "₹1,13,000": ఒక లక్ష పదమూడు వేల రూపాయలు
  "₹84,000": ఎనభై నాలుగు వేల రూపాయలు
  "₹2.35 లక్షలు": రెండు లక్షల ముప్పై ఐదు వేలు
  "₹4,500": నాలుగు వేల ఐదు వందల రూపాయలు
  "₹100": వంద రూపాయలు
  "₹300": మూడు వందల రూపాయలు
  "₹55": యాభై ఐదు రూపాయలు
  "₹40": నలభై రూపాయలు
  "₹15": పదిహేను రూపాయలు
  "300": మూడు వందల
  "240": రెండు వందల నలభై
  "152": నూట యాభై రెండు
  "250": రెండు వందల యాభై
  "20%": ఇరవై శాతం
  "40%": నలభై శాతం
  "19": పందొమ్మిది
  "12": పన్నెండు
  "30": ముప్పై
---

<!--
Every figure comes from `python3 tally.py --table` / `--cities` (research.md, checked 2026-11-25).
The running tally rounds each cost line to the rupee, so the day closes at ₹3,764 where the
unrounded model says ₹3,762. Derived figures (month, slow day, Bengaluru) are spoken as "సుమారు".
On-screen rule (owner, 2026-12-01): labels/tags in English; Telugu only for hook, headlines, pills, stamps, end card.
LPG ₹3,081 is the Nov 2026 Hyderabad rate: recheck the 1 Dec revision before the voice is bought.
Shots: all pinned (gate 4, 2026-12-01); sources in footage/picks_v2.json, review/shots_contact_sheet_v2.md.
-->

## Scene 1 — గల్లా పెట్టె
visual: footage
shots:
  - {file: footage/rs1_0.mp4}
  - {file: footage/s6_2.mp4}   # dosa spread on a tawa (real, kept from 8:22 cut; was mislabelled gas)
  - {file: footage/rs1_2.mp4}
  - {file: footage/rs1_3.mp4}
image: a busy roadside tiffin centre in Hyderabad at 8am, documentary photo
hook:
  seconds: 12   # cap; times from v1 word times (రోజుకి 3.8 s, కానీ 8.2 s, line ends 13.1 s)
  beats:
    - {at: 0, headline: "ఒక టిఫిన్ సెంటర్", sub: "హైదరాబాద్ · ఉదయం 8"}
    - {at: 3.8, headline: "రోజుకి ₹12,000", sub: "300 ప్లేట్లు"}
    - {at: 8.2, headline: "మిగిలేది ఎంత?", sub: "ఒక నంబర్ అనుకోండి…"}
narration: |
  ఉదయం ఎనిమిది గంటలు. హైదరాబాద్‌లో ఒక టిఫిన్ సెంటర్. రోజుకి 300 ప్లేట్లు, గల్లాలో ₹12,000.
  కానీ అన్ని ఖర్చులు పోగా యజమానికి మిగిలేది ఎంత? ఒక నంబర్ అనుకోండి.

## Scene 2 — అమ్మకం
visual: footage
shots:
  - {file: footage/rs2_0.mp4}
  - {file: footage/rs2_1.mp4}
image: customers eating idli at a small South Indian breakfast eatery, documentary photo
tally: {label: Cash box, value: 12000}
progress: "Sales"
calc:
  - {label: Sales, expr: "300 × ₹40", amount: 12000}
beats:
  - {text: "గ్యాస్ కంటే పెద్దది · చివర్లో", cue: చివర్లో}
narration: |
  ఇడ్లీ, దోశ, వడ, పూరీ. సగటున ఒక ప్లేట్ ₹40. 300 ప్లేట్లు అంటే రోజుకి ₹12,000.
  ఇది అమ్మకం మాత్రమే, లాభం కాదు. చివర్లో, గ్యాస్ ధర కంటే పెద్ద విషయం ఒకటి చూద్దాం.
  ధరలు నవంబర్ నాటివి, మిగతావి మా అంచనాలు.

## Scene 3 — ఒక ప్లేట్‌లో ఏముంది
visual: typographic
layout: donut
unit: ₹
parts:
  - {label: Idli rice, value: 3.00, cue: బియ్యం}
  - {label: Urad dal, value: 2.40, cue: పప్పు}
  - {label: Oil, value: 1.62, cue: నూనె}
  - {label: "Chutney, sambar", value: 6.00, cue: సాంబార్}
  - {label: Wastage 8%, value: 1.04, cue: మిగిలిపోయే}
center: {value: 14.06, label: per plate}
tally: {label: Cash box, value: 12000}
progress: "Costs"
narration: |
  ఒక ప్లేట్‌లో ఏముంది? ఇడ్లీ బియ్యం, మినప పప్పు, కొంచెం నూనె, చట్నీ, సాంబార్.
  మిగిలిపోయే పిండి, పాడయ్యే చట్నీ కూడా ఖర్చే. అన్నీ కలిపి ఒక ప్లేట్‌కి ₹14.06.

## Scene 4 — పదార్థాలు, గ్యాస్, అద్దె
visual: footage
shots:
  - {file: footage/rs4_0.mp4}
  - {file: footage/s6_0.mp4}
  - {file: footage/s16_2.mp4}   # shuttered shops at dawn (real, kept from 8:22 cut)
image: blue flames of a commercial gas burner in a restaurant kitchen, documentary photo
tally: {label: Cash box, value: 5967}
progress: "Costs"
calc:
  - {label: Ingredients, expr: "300 × ₹14.06", amount: -4218}
  - {label: "LPG 19 kg · 12 a month", expr: "12 × ₹3,081 ÷ 30", amount: -1232}
  - {label: "Rent · 250 sq ft (est.)", expr: "₹17,500 ÷ 30", amount: -583}
narration: |
  300 ప్లేట్లకి పదార్థాలే రోజుకి ₹4,218. ఇదే అతి పెద్ద ఖర్చు.
  తర్వాత గ్యాస్. 19 కిలోల కమర్షియల్ సిలిండర్ ₹3,081. నెలకి 12 సిలిండర్లు, అంటే రోజుకి ₹1,232.
  250 చదరపు అడుగుల చిన్న షాపు అద్దె నెలకి సుమారు ₹17,500. రోజుకి ₹583.

## Scene 5 — జీతాలు, చిన్న ఖర్చులు
visual: footage
shots:
  - {file: footage/rs5_0.mp4}
  - {file: footage/rs5_1.mp4}
image: two cooks working at the stove of a small Indian restaurant kitchen, documentary photo
tally: {label: Cash box, value: 3764}
progress: "Costs"
calc:
  - {label: Tiffin master, expr: "₹29,000 ÷ 30", amount: -967}
  - {label: 2 helpers, expr: "2 × ₹14,000 ÷ 30", amount: -933}
  - {label: "Parcel, power, licences", expr: "₹150 + ₹150 + ₹3", amount: -303}
narration: |
  ఒక టిఫిన్ మాస్టర్‌కి నెలకి ₹29,000. ఇద్దరు హెల్పర్లకి ఒక్కొక్కరికి ₹14,000. రోజుకి ₹1,900.
  పార్సెల్ కవర్లు, కరెంట్, నీళ్లు, లైసెన్సులు కలిపి ఇంకో ₹303.
  రోజు చివర్లో గల్లాలో మిగిలేది ₹3,764.

## Scene 6 — ₹12,000 ఎక్కడికి పోయింది
visual: typographic
layout: waterfall
style: isometric
unit: ₹
start: {label: Sales, value: 12000}
steps:
  - {label: Ingredients, value: -4218, cue: పదార్థాలకే}
  - {label: Wages, value: -1900, cue: జీతాలు}
  - {label: LPG, value: -1232, cue: గ్యాస్}
  - {label: Rent, value: -583, cue: అద్దె}
  - {label: Other, value: -303, cue: కాదు}
end: {label: Kept, value: 3764, cue: యజమానికి}
progress: "Kept"
beats_overlay: true
beats:
  - {text: "₹100లో ₹31", cue: ముప్పై, place: bottom_left}
narration: |
  ₹12,000 ఎక్కడికి పోయిందో చూద్దాం. ఖర్చులో సగానికి పైగా పదార్థాలకే. తర్వాత జీతాలు, గ్యాస్.
  అద్దె అనుకున్నంత పెద్దది కాదు.
  అంటే ప్రతి వంద రూపాయల అమ్మకంలో యజమానికి మిగిలేది సుమారు ముప్పై ఒక్క రూపాయలు.

## Scene 7 — బ్రేక్-ఈవెన్, వర్షం రోజు
visual: typographic
layout: line
points: [[0, -3868], [152, -1], [240, 2240], [300, 3764]]   # y = 25.44·x − 3,868 (tally.py); 240 → ₹2,236 ≈ ₹2,240 as spoken
y_range: [-6000, 7500]   # headroom: the 240 dot label sits below the break-even label
unit: ₹
x_label: Plates a day
y_label: Kept a day
mark: {x: 152, label: Break-even, cue: "152"}
dots:
  - {x: 240, label: 240 plates, cue: "240"}   # last dot: dots are one moving marker; a cue:false dot after it hid it in v1
beats:
  - {text: "Fixed costs −₹3,868 a day", cue: "₹3,868.", style: tag, place: bottom_right}
  - {text: "Sales −20%", cue: "20%", style: tag, place: bottom_right}
  - {text: "Profit −40%", cue: "40%", style: tag, place: bottom_right}
narration: |
  గ్యాస్, అద్దె, జీతాలు, కరెంట్, లైసెన్సులు — ప్లేట్లు అమ్మినా అమ్మకపోయినా కట్టాల్సిందే. రోజుకి ₹3,868.
  వాటిని కవర్ చేయడానికి రోజుకి 152 ప్లేట్లు కావాలి.
  వర్షం పడిన రోజు 240 ప్లేట్లే అమ్ముడుపోతే? అమ్మకం 20% తగ్గుతుంది.
  కానీ మిగులు సుమారు ₹2,240 అవుతుంది. అంటే దాదాపు 40% తక్కువ.

## Scene 8 — గ్యాస్ పెంపు vs ధర పెంపు
visual: typographic
layout: bar_compare
style: extruded
bars:
  - {label: LPG +₹100, value: 40, unit: "₹{v}/day", icon: flame, cue: సిలిండర్}
  - {label: Plate +₹1, value: 300, unit: "₹{v}/day", cue: ఒక్క}
beats:
  - {text: "ధరే అసలు కీలకం", cue: అసలు, style: stamp, place: bottom_right}
narration: |
  ఇప్పుడు మొదట్లో చెప్పిన విషయం. గ్యాస్ ధర పెరిగితే సెంటర్ మునిగిపోతుందా?
  సిలిండర్ ₹100 పెరిగితే, రోజుకి నలభై రూపాయల అదనపు ఖర్చు మాత్రమే.
  కానీ ప్లేట్ ధర ఒక్క రూపాయి పెంచితే, రోజుకి ₹300 అదనంగా వస్తాయి.
  గ్యాస్ కంటే ప్లేట్ ధరే అసలు కీలకం.

## Scene 9 — నెల లెక్క
visual: typographic
layout: bar_compare
style: stacked
slab: 0.03764        # one slab = one day's ₹3,764 (tally.py); 30 days ≈ ₹1.13 L
bars:
  - {label: Month kept (30 days), value: 1.13, unit: "₹{v} L", cue: "30"}
  - {label: Tiffin master's pay, value: 0.29, unit: "₹{v} L", cue: మాస్టర్}
  - {label: After owner's own pay, value: 0.84, unit: "₹{v} L", cue: నిజంగా}
beats_overlay: true
beats:
  - {text: "12 hours a day", cue: గంటలు, style: tag, place: bottom_left}
  - {text: "Advance · repairs · holidays", cue: అడ్వాన్స్, style: tag, place: bottom_left}
narration: |
  30 రోజులు తెరిచి ఉంటే, నెలకి సుమారు ₹1,13,000. టిఫిన్ మాస్టర్ జీతానికి దాదాపు నాలుగు రెట్లు.
  కానీ యజమాని రోజుకి 12 గంటలు పనిచేస్తాడు. తన సొంత జీతం ₹29,000 తీసేస్తే,
  వ్యాపారం నిజంగా ఇచ్చేది సుమారు ₹84,000. షాపు అడ్వాన్స్, రిపేర్లు, సెలవులు — ఆ రిస్క్ అంతా యజమానిదే.

## Scene 10 — బెంగళూరులో అదే సెంటర్
visual: typographic
layout: bar_compare
style: extruded
bars:
  - {label: Hyderabad · ₹40 plate, value: 1.13, unit: "₹{v} L", cue: హైదరాబాద్}
  - {label: "Bengaluru · ₹55 plate (est.)", value: 2.35, unit: "₹{v} L", cue: "₹2.35"}
beats:
  - {text: "Costs +₹400 a day", cue: జీతాలు, style: tag}
  - {text: "+₹15 a plate", cue: పదిహేను, style: tag}
  - {text: "₹12,000 → ₹16,500", cue: "₹4,500", style: counter, sub: "+₹4,500 sales a day"}
narration: |
  ఇదే సెంటర్ బెంగళూరులో పెడితే? అక్కడ జీతాలు ఎక్కువ. రోజు ఖర్చు సుమారు నాలుగు వందల రూపాయలు ఎక్కువ.
  అయినా నెలకి మిగిలేది సుమారు ₹2.35 లక్షలు. హైదరాబాద్‌కి దాదాపు రెట్టింపు.
  కారణం ఖర్చు కాదు, ధర. బెంగళూరు దర్శినిలో సగటు ప్లేట్ సుమారు ₹55 అని మా అంచనా.
  ప్లేట్‌కి పదిహేను రూపాయలు ఎక్కువ. అంటే రోజుకి ₹4,500 ఎక్కువ అమ్మకం.

## Scene 11 — మీ ఊరిలో ఎంత?
visual: typographic
layout: big_stat
align: top   # keep the lower 60% clear for YouTube end-screen cards
headline: ఇడ్లీ ప్లేట్ ఎంత?
sub: మీ ఊరిలో? కామెంట్‌లో చెప్పండి
beats:
  - {text: "₹12,000 → ₹3,764", cue: గల్లాలో, style: counter, sub: "kept a day", place: top_band}
  - {text: "అంచనా", cue: అంచనాలు., style: stamp, place: top_band}
  - {text: "తర్వాత: Swiggy బిర్యానీ లెక్క", cue: వచ్చే, place: top_band}
narration: |
  కాబట్టి పన్నెండు వేల రూపాయల గల్లాలో యజమానికి మిగిలేది సుమారు ₹3,764. దాన్ని నిర్ణయించేవి మూడు:
  రోజుకి ఎన్ని ప్లేట్లు, ప్లేట్‌కి ఎంత ధర, యజమాని సొంత కష్టం.
  ఇవి మా అంచనాలు. సోర్సెస్ డిస్క్రిప్షన్‌లో ఉన్నాయి.
  మీ ఊరిలో ఇడ్లీ ప్లేట్ ఎంత? కామెంట్‌లో చెప్పండి.
  వచ్చే వీడియోలో Swiggyలో ఒక బిర్యానీ ఆర్డర్ లెక్క చూద్దాం.
