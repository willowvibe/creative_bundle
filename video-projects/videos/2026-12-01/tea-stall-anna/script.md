---
title: మీ ₹15 చాయ్‌లో ఎవరికి ఎంత?
aspect_ratio: "16:9"
voice: elevenlabs:ATYMJR0SnaN1mSrsnZEi
voice_model: eleven_v4
voice_language: te
voice_pace: 1.0
narration_mode: per_scene
design: cream_editorial
target_seconds: 230   # ~396 words; owner voice ran ~104 words/min on the Shorts → ≈ 3:50
music_mood: warm hyderabadi street morning, soft tabla, unobtrusive
reuse_threshold: 0.30
captions: {mode: sidecar}
icon_style: sticker   # owner pick 2026-12-02: sticker icons + pop/draw/alive/coin/pulse motion
pronunciations:
  "₹15": పదిహేను రూపాయలు
  "₹70": డెబ్బై రూపాయలు
  "₹4.20": నాలుగు రూపాయల ఇరవై పైసలు
  "₹3.15": మూడు రూపాయల పదిహేను పైసలు
  "₹1.05": ఒక రూపాయి ఐదు పైసలు
  "₹3,094": మూడు వేల తొంభై నాలుగు రూపాయలు
  "₹1.55": ఒక రూపాయి యాభై ఐదు పైసలు
  "₹600": ఆరు వందల రూపాయలు
  "₹1.50": ఒకటిన్నర రూపాయి
  "₹1.35": ఒక రూపాయి ముప్పై ఐదు పైసలు
  "₹9,000": తొమ్మిది వేల రూపాయలు
  "₹5.57": ఐదు రూపాయల యాభై ఏడు పైసలు
  "₹2,228": రెండు వేల రెండు వందల ఇరవై ఎనిమిది రూపాయలు
  "₹67,000": అరవై ఏడు వేల రూపాయలు
  "₹280": రెండు వందల ఎనభై రూపాయలు
  "₹365": మూడు వందల అరవై ఐదు రూపాయలు
  "₹2": రెండు రూపాయలు
  "₹1,440": వెయ్యి నాలుగు వందల నలభై రూపాయలు
  "400": నాలుగు వందల
  "75": డెబ్బై ఐదు
  "60": అరవై
  "47": నలభై ఏడు
  "35": ముప్పై ఐదు
  "10": పది
  "4": నాలుగు
  "43": నలభై మూడు
  "36": ముప్పై ఆరు
  "28": ఇరవై ఎనిమిది
  "25": ఇరవై ఐదు
  "24": ఇరవై నాలుగు
  "16": పదహారు
  "12": పన్నెండు
  "50": యాభై
  "8": ఎనిమిది
  "5": ఐదు
  "9": తొమ్మిది
  "GST": జీ ఎస్ టీ
---

<!--
Every figure comes from `python3 tally.py --table` (research.md, checked 2026-12-02). The display split rounds each
row to paise and adds up to exactly ₹15.00. Estimates (cups, cup price, recipe, helper, rent, cylinder days, the 75%
farmer share) are said as అనుకుందాం / అంచనా. The anna is an imagined, average stall (owner, 2026-12-01).
Gate 4 done 2026-12-02: every footage shot is pinned stock video (credits in footage/picks.json; contact sheets review/shots_contact_sheet_1.jpg, _2.jpg).
-->

## Scene 1 — మా ఆఫీస్ బయట అన్న
visual: footage
shots:
  - {file: footage/s1_0.mp4}
  - {file: footage/s1_1.mp4}
  - {file: footage/s1_2.mp4}
  - {file: footage/s1_3.mp4}
hook:
  seconds: 12
  beats:
    - {at: 0, headline: "₹15", sub: "ఒక కప్పు చాయ్"}
    - {at: 7.2, headline: "అన్నకి ఎంత?", sub: "మిగతాది ఎవరికి?"}
    - {at: 11.35, headline: "ఒక నంబర్ అనుకోండి"}
tally: {label: ₹15లో మిగిలేది, value: 15}
narration: |
  మా ఆఫీస్ బయట ఒక టీ అన్న ఉంటాడు, ఎప్పుడూ full busy.
  నిన్న ₹15 ఇస్తూ అనిపించింది. ఇందులో అన్నకి ఎంత మిగుల్తది? మిగతాది ఎవరికి పోతది?
  మీరు కూడా ఒక నంబర్ అనుకోండి.


## Scene 2 — ఒక average బండి
visual: typographic
layout: big_stat
headline: "400"
sub: కప్పులు రోజుకి · కప్పు ₹15 · అంచనా
icon: tea-glass
beats:
  - {text: "ధరలు: డిసెంబర్ 2026", cue: ధరలు, style: tag}
  - {text: "ఆకుకి ఎంత?", cue: ఆకుకి, style: tag}
narration: |
  ఆ అన్న లెక్కలు మనకి తెలీదు కదా, అందుకే ఒక average బండి అనుకుందాం.
  రోజుకి 400 కప్పులు అమ్ముతాడు, కప్పు ₹15. ధరలు మాత్రం ఈ నెలవే.
  ఈ చాయ్‌కి పేరు ఇచ్చిన ఆకుకి ఎంత వస్తదో కాసేపట్లో చూద్దాం. షాక్ అవుతారు.


## Scene 3 — పాలు
visual: footage
shots:
  - {file: footage/s3_0.mp4}
  - {file: footage/s3_1.mp4}
  - {file: footage/s3_2.mp4}
tally: {label: ₹15లో మిగిలేది, value: 10.80}
calc:
  - {label: పాలు, expr: "60 ml × ₹70/L", amount: -4.20, icon: milk}
  - {label: పాల రైతుకి, expr: "₹4.20 × 0.75", amount: 3.15, in_tally: false, icon: farmer}
  - {label: డెయిరీకి, expr: "₹4.20 − ₹3.15", amount: 1.05, in_tally: false, icon: truck}
narration: |
  ముందు పాలు. ఒక కప్పులో దాదాపు 60 ml పాలు పడతాయి. Vijaya పాలు లీటర్ ₹70, అంటే కప్పుకి ₹4.20.
  Cooperative డెయిరీలు రూపాయిలో దాదాపు 75 పైసలు రైతుకి ఇస్తాయని అంచనా.
  అంటే మన కప్పులో ₹3.15 రైతుకి. మిగతా ₹1.05 డెయిరీకి, packing, transport కోసం పోతాయి.


## Scene 4 — గ్యాస్ సిలిండర్
visual: footage
shots:
  - {file: footage/s4_0.mp4}
  - {file: footage/s4_1.mp4}
tally: {label: ₹15లో మిగిలేది, value: 9.25}
calc:
  - {label: గ్యాస్, expr: "₹3,094 ÷ 5 రోజులు ÷ 400", amount: -1.55, icon: lpg-cylinder}
  - {label: "అందులో GST", expr: "₹1.55 × 18 ÷ 118", amount: 0.24, in_tally: false, icon: indian-rupee}
narration: |
  తర్వాత గ్యాస్. Commercial సిలిండర్ ధర ఈ నెల ₹3,094. ఒక సిలిండర్ 5 రోజులు వస్తది అనుకుంటే, కప్పుకి ₹1.55.
  అందులో 24 పైసలు GST రూపంలో ప్రభుత్వానికి పోతాయి.

## Scene 5 — హెల్పర్, అద్దె, కప్పు
visual: footage
shots:
  - {file: footage/s5_0.mp4}
  - {file: footage/s5_1.mp4}
  - {file: footage/s5_2.mp4}
tally: {label: ₹15లో మిగిలేది, value: 6.40}
calc:
  - {label: హెల్పర్, expr: "₹600 ÷ 400", amount: -1.50, icon: helper}
  - {label: అద్దె, expr: "₹9,000 ÷ 30 ÷ 400", amount: -0.75, icon: store}
  - {label: పేపర్ కప్పు, expr: "ఒక్కటి", amount: -0.60, icon: cup-soda}
narration: |
  బండి దగ్గర ఒక హెల్పర్ ఉంటాడు. అతని జీతం రోజుకి ₹600, అంటే కప్పుకి ₹1.50.
  బండి పెట్టిన spotకి అద్దె నెలకి ₹9,000. అది కప్పుకి 75 పైసలు పడతది.
  పేపర్ కప్పుకి ఇంకో 60 పైసలు అవుతది.


## Scene 6 — చక్కెర
visual: footage
shots:
  - {file: footage/s6_0.mp4}
  - {file: footage/s6_1.mp4}
tally: {label: ₹15లో మిగిలేది, value: 6.04}
calc:
  - {label: చక్కెర, expr: "8 g × ₹45 ÷ 1000", amount: -0.36, icon: candy}
  - {label: చెరకు రైతుకి, expr: "₹365/క్వింటాల్ చెరకు", amount: 0.28, in_tally: false, icon: sugarcane}
  - {label: మిల్లుకి, expr: "₹0.36 − ₹0.28", amount: 0.08, in_tally: false, icon: factory}
beats:
  - {text: "1 క్వింటాల్ చెరకు ≈ 10 kg చక్కెర", cue: క్వింటాల్, style: tag}
narration: |
  ఒక కప్పులో చక్కెర దాదాపు 8 గ్రాములు పడతది, అంటే 36 పైసలు.
  చెరకుకి ప్రభుత్వం పెట్టిన ధర క్వింటాల్‌కి ₹365. క్వింటాల్ చెరకు నుంచి దాదాపు 10 కిలోల చక్కెర వస్తది.
  ఆ లెక్కన మన కప్పులో 28 పైసలు చెరకు రైతుకి పోతాయి. మిగతా 8 పైసలు మిల్లుకి వెళ్తాయి.


## Scene 7 — టీ ఆకు
visual: footage
shots:
  - {file: footage/s7_0.mp4}
  - {file: footage/s7_1.mp4}
  - {file: footage/s7_2.mp4}
tally: {label: ₹15లో మిగిలేది, value: 5.57}
calc:
  - {label: టీ పొడి, expr: "2.5 g × ₹189/kg", amount: -0.47, icon: leaf}
  - {label: ఆకు కోసిన అక్కకి, expr: "₹280/రోజు ÷ 25 kg ఆకు", amount: 0.12, in_tally: false, icon: plucker}
  - {label: కంపెనీలకి, expr: "₹0.47 − ₹0.12", amount: 0.35, in_tally: false, icon: factory}
beats:
  - {text: "1 kg టీ పొడి ≈ 4 kg పచ్చి ఆకు", cue: పచ్చి, style: tag}
narration: |
  ఒక కప్పులో టీ పొడికి 47 పైసలు అవుతది.
  Assam తోటల్లో ఆకు కోసే అక్కకి రోజు కూలి ₹280 వస్తది. ఆమె రోజంతా దాదాపు 25 కిలోల ఆకు కోస్తది.
  ఒక కిలో టీ పొడికి దాదాపు 4 కిలోల పచ్చి ఆకు కావాలి.
  అంటే మన కప్పు ఆకుకి, ఆ అక్కకి వచ్చేది కేవలం 12 పైసలు. మిగతా 35 పైసలు తోటకి, factoryకి, కంపెనీకి పోతాయి.


## Scene 8 — 12 పైసలు
visual: typographic
layout: big_stat
headline: "12 పైసలు"
sub: ఒక కప్పులో · ఆకు కోసిన అక్కకి
icon: leaf
beats:
  - {text: "పేపర్ కప్పు: 60 పైసలు", cue: పేపర్, style: tag}
  - {text: "5×", cue: ఐదు, style: tag}
narration: |
  చాయ్‌కి పేరు ఇచ్చిందే ఈ ఆకు.
  కానీ పేపర్ కప్పుకే 60 పైసలు పోతది. ఆకు కోసిన అక్కకి వచ్చే దానికంటే అది ఐదు రెట్లు.


## Scene 9 — ₹15 ఎవరికి ఎంత
visual: typographic
layout: waterfall
unit: ₹
decimals: 2
start: {label: మీ కప్పు, value: 15, icon: tea-glass}
steps:
  - {label: పాల రైతు, value: -3.15, icon: farmer, cue: రైతుకి}
  - {label: గ్యాస్, value: -1.55, icon: lpg-cylinder, cue: గ్యాస్‌కి}
  - {label: హెల్పర్, value: -1.50, icon: helper, cue: హెల్పర్‌కి}
  - {label: డెయిరీ, value: -1.05, icon: truck, cue: డెయిరీకి}
  - {label: "అద్దె + కప్పు", value: -1.35, icon: store, cue: అద్దె}
  - {label: చెరకు రైతు, value: -0.28, icon: sugarcane, cue: చెరకు}
  - {label: "మిల్లు, టీ కంపెనీ", value: -0.43, icon: factory, cue: మిల్లుకి}
  - {label: ఆకు కోసిన అక్క, value: -0.12, icon: plucker, cue: అక్కకి}
end: {label: అన్న, value: 5.57, icon: tea-glass, cue: అన్నకి}
tally: {label: ₹15లో మిగిలేది, value: 5.57}
narration: |
  ఇప్పుడు మొత్తం ₹15 ఒక్కసారి చూద్దాం.
  పాల రైతుకి ₹3.15 వెళ్తాయి, గ్యాస్‌కి ₹1.55. హెల్పర్‌కి ₹1.50, డెయిరీకి ₹1.05 పోతాయి.
  అద్దె, కప్పుకి కలిపి ₹1.35 పోతది. చెరకు రైతుకి 28 పైసలు, మిల్లుకి, టీ కంపెనీకి కలిపి 43 పైసలు వెళ్తాయి.
  ఆకు కోసిన అక్కకి 12 పైసలు వస్తాయి. చివరికి అన్నకి ₹5.57 మిగుల్తది.


## Scene 10 — అన్న రోజు
visual: footage
shots:
  - {file: footage/s10_0.mp4}
  - {file: footage/s10_1.mp4}
tally: {label: అన్నకి, value: 5.57}
calc:
  - {label: రోజుకి, expr: "400 × ₹5.57", amount: 2228, in_tally: false, icon: tea-glass}
  - {label: నెలకి, expr: "₹2,228 × 30", amount: 66840, in_tally: false, icon: calendar, cue: "67,000"}
beats:
  - {text: "≈ ₹67,000 · అంచనా", cue: నెలకి, style: tag}
  - {text: "5 AM – 9 PM · 16 గంటలు", cue: పొద్దున్న, style: tag}
narration: |
  కప్పుకి ₹5.57 అంటే తక్కువ అనిపిస్తది. కానీ 400 కప్పులకి రోజుకి ₹2,228 అవుతది.
  నెలకి దాదాపు ₹67,000 వస్తది. బాగానే ఉంది కదా?
  కానీ దీనికోసం అన్న పొద్దున్న 5 నుంచి రాత్రి 9 దాకా, రోజుకి 16 గంటలు నిలబడతాడు.


## Scene 11 — అక్క రోజంతా vs అన్న 50 కప్పులు
visual: typographic
layout: bar_compare
style: extruded
bars:
  - {label: "అక్క · రోజంతా ఆకు కోస్తే", value: 280, unit: "₹{v}", icon: plucker, cue: రోజంతా}
  - {label: "అన్న · 50 కప్పులు అమ్మితే", value: 279, unit: "₹{v}", icon: tea-glass, cue: "50"}
narration: |
  ఇంకో లెక్క చూడండి. ఆ అక్క రోజంతా కష్టపడితే వచ్చేది ₹280.
  దాదాపు అంతే డబ్బు మన అన్నకి 50 కప్పులు అమ్మితే వచ్చేస్తది.


## Scene 12 — పాల రేటు పెరిగితే
visual: typographic
layout: big_stat
headline: "−₹1,440"
sub: నెలకి · పాలు లీటర్‌కి ₹2 పెరిగితే
icon: milk
beats:
  - {text: "పాలు ↑ → చాయ్ ↑", cue: అందుకే, style: tag}
narration: |
  పాల rate లీటర్‌కి ₹2 పెరిగితే, అన్నకి నెలకి ₹1,440 తగ్గుతది.
  అందుకే పాల rate పెరుగుతూ ఉంటే, చాయ్ rate కూడా పెంచాల్సి వస్తది.


## Scene 13 — మళ్ళీ మా అన్న దగ్గర
visual: footage
shots:
  - {file: footage/s13_0.mp4}
  - {file: footage/s13_1.mp4}
align: top
beats:
  - {text: "₹15 → అన్న ₹5.57 · అక్క 12 పైసలు", cue: అందులో, place: top_band}
  - {text: "అంచనా", cue: అంచనాలు, style: stamp, place: top_band}
narration: |
  రేపు పొద్దున్న అన్నకి ₹15 ఇచ్చేటప్పుడు ఈ లెక్క గుర్తొస్తది.
  అందులో అన్నకి ₹5.57 మిగుల్తది, ఆకు కోసిన అక్కకి 12 పైసలే వస్తాయి.
  ఇవి మా అంచనాలు. పూర్తి లెక్కలు, sources description‌లో పెట్టాం.
  మీ ఏరియాలో కప్పు చాయ్ ఎంత? కామెంట్‌లో చెప్పండి.

