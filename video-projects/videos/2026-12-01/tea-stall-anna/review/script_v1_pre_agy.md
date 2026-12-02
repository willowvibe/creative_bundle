---
title: మీ ₹15 చాయ్‌లో ఎవరికి ఎంత?
aspect_ratio: "16:9"
voice: elevenlabs:ATYMJR0SnaN1mSrsnZEi
voice_model: eleven_v4
voice_language: te
voice_pace: 1.0
narration_mode: per_scene
design: cream_editorial
target_seconds: 260   # 386 words ≈ 4:20; 3–5 min rule
music_mood: warm hyderabadi street morning, soft tabla, unobtrusive
reuse_threshold: 0.30
captions: {mode: sidecar}
progress: ["Milk", "Stall", "Sugar & tea", "Split"]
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
Gate 4 (shots) is not done yet: `query:` lines are search notes, and every footage scene gets pinned `file:` shots.
-->

## Scene 1 — మా ఆఫీస్ బయట అన్న
visual: footage
image: "placeholder only, never generated (present-day shots are pinned stock video at gate 4)"
shots:
  - {query: "busy tea stall india morning crowd"}
  - {query: "pouring chai from height street india"}
  - {query: "paper cup chai hand street"}
  - {query: "indian rupee coins notes hand payment street"}
hook:
  seconds: 12
  beats:
    - {at: 0, headline: "₹15", sub: "ఒక కప్పు చాయ్"}
    - {at: 5.5, headline: "అన్నకి ఎంత?", sub: "మిగతాది ఎవరికి?"}
    - {at: 9.5, headline: "ఒక నంబర్ అనుకోండి"}
tally: {label: ₹15లో మిగిలేది, value: 15}
narration: |
  రోజూ మా ఆఫీస్ బయట ఒక టీ అన్న దగ్గర చాయ్ తాగుతా. ఎప్పుడు చూసినా full busy.
  నిన్న ₹15 ఇస్తూ అనిపించింది, ఈ పదిహేను రూపాయల్లో అసలు అన్నకి ఎంత? మిగతాది ఎవరికి పోతది?
  మీరు కూడా ఒక నంబర్ అనుకోండి.

## Scene 2 — ఒక average బండి
visual: typographic
layout: big_stat
headline: "400 కప్పులు"
sub: రోజుకి · కప్పు ₹15 · అంచనా
icon: tea-glass
beats:
  - {text: "ధరలు: డిసెంబర్ 2026", cue: ధరలు, style: tag}
  - {text: "చివర్లో: 12 పైసలు?", cue: చివర్లో, style: tag}
narration: |
  ఆ అన్న లెక్కలు మనకి తెలీదు కదా, అందుకే ఒక average బండి అనుకుందాం.
  రోజుకి 400 కప్పులు, కప్పు ₹15. ధరలు మాత్రం ఈ నెలవే.
  చివర్లో ఒక చిన్న లెక్క ఉంది. ఈ చాయ్‌కి పేరు ఇచ్చిన ఆకుకి ఎంత వస్తదో చూస్తే షాక్ అవుతారు.

## Scene 3 — పాలు
visual: footage
image: "placeholder only, never generated (present-day shots are pinned stock video at gate 4)"
shots:
  - {query: "milk boiling large pot street stall"}
  - {query: "milk packets delivery india morning"}
  - {query: "dairy farmer buffalo milking india"}
tally: {label: ₹15లో మిగిలేది, value: 10.80}
progress: "Milk"
calc:
  - {label: పాలు, expr: "60 ml × ₹70/L", amount: -4.20, icon: milk}
  - {label: పాల రైతుకి, expr: "₹4.20 × 0.75", amount: 3.15, in_tally: false, icon: user}
  - {label: డెయిరీకి, expr: "₹4.20 − ₹3.15", amount: 1.05, in_tally: false, icon: truck}
narration: |
  ముందు పాలు. ఒక కప్పులో దాదాపు 60 ml పాలు. Vijaya పాలు లీటర్ ₹70, అంటే కప్పుకి ₹4.20.
  ఇందులో పెద్ద భాగం పాల రైతుకే పోతది. Cooperative డెయిరీలు రూపాయిలో 75 పైసలు దాకా రైతుకి ఇస్తాయి.
  అంటే మన కప్పులో ₹3.15 రైతుకి. మిగతా ₹1.05 డెయిరీకి, packing, transport కోసం పోతాయి.

## Scene 4 — గ్యాస్ సిలిండర్
visual: footage
image: "placeholder only, never generated (present-day shots are pinned stock video at gate 4)"
shots:
  - {query: "gas stove blue flame kettle tea"}
  - {query: "lpg cylinder delivery india"}
tally: {label: ₹15లో మిగిలేది, value: 9.25}
progress: "Stall"
calc:
  - {label: గ్యాస్, expr: "₹3,094 ÷ 5 రోజులు ÷ 400", amount: -1.55, icon: lpg-cylinder}
  - {label: "అందులో GST", expr: "₹1.55 × 18 ÷ 118", amount: 0.24, in_tally: false, icon: indian-rupee}
narration: |
  తర్వాత గ్యాస్. Commercial సిలిండర్ ధర ఈ నెల ₹3,094. ఒక సిలిండర్ 5 రోజులు వస్తది అనుకుంటే, కప్పుకి ₹1.55.
  అందులో 24 పైసలు GST రూపంలో ప్రభుత్వానికి పోతాయి.

## Scene 5 — హెల్పర్, అద్దె, కప్పు
visual: footage
image: "placeholder only, never generated (present-day shots are pinned stock video at gate 4)"
shots:
  - {query: "young man washing glasses tea stall"}
  - {query: "roadside tea stall footpath city"}
  - {query: "stack of paper cups tea"}
tally: {label: ₹15లో మిగిలేది, value: 6.40}
calc:
  - {label: హెల్పర్, expr: "₹600 ÷ 400", amount: -1.50, icon: hand-helping}
  - {label: అద్దె, expr: "₹9,000 ÷ 30 ÷ 400", amount: -0.75, icon: store}
  - {label: పేపర్ కప్పు, expr: "ఒక్కటి", amount: -0.60, icon: cup-soda}
narration: |
  బండి దగ్గర ఒక హెల్పర్ ఉంటాడు. రోజుకి ₹600, కప్పుకి ₹1.50.
  బండి పెట్టిన spotకి అద్దె నెలకి ₹9,000, కప్పుకి 75 పైసలు.
  పేపర్ కప్పు ఇంకో 60 పైసలు.

## Scene 6 — చక్కెర
visual: footage
image: "placeholder only, never generated (present-day shots are pinned stock video at gate 4)"
shots:
  - {query: "sugarcane field harvest india"}
  - {query: "spoon sugar tea"}
tally: {label: ₹15లో మిగిలేది, value: 6.04}
progress: "Sugar & tea"
calc:
  - {label: చక్కెర, expr: "8 g × ₹45 ÷ 1000", amount: -0.36, icon: candy}
  - {label: చెరకు రైతుకి, expr: "₹365/క్వింటాల్ చెరకు", amount: 0.28, in_tally: false, icon: sugarcane}
  - {label: మిల్లుకి, expr: "₹0.36 − ₹0.28", amount: 0.08, in_tally: false, icon: factory}
narration: |
  చక్కెర ఒక కప్పుకి దాదాపు 8 గ్రాములు, అంటే 36 పైసలు.
  చెరకుకి ప్రభుత్వం పెట్టిన ధర క్వింటాల్‌కి ₹365. ఆ లెక్కన మన కప్పులో 28 పైసలు చెరకు రైతుకి.

## Scene 7 — టీ ఆకు
visual: footage
image: "placeholder only, never generated (present-day shots are pinned stock video at gate 4)"
shots:
  - {query: "tea plantation women plucking leaves assam"}
  - {query: "tea leaves basket plantation"}
  - {query: "tea powder spoon kettle"}
tally: {label: ₹15లో మిగిలేది, value: 5.57}
calc:
  - {label: టీ పొడి, expr: "2.5 g × ₹189 ÷ 1000", amount: -0.47, icon: leaf}
  - {label: ఆకు కోసిన అక్కకి, expr: "₹280/రోజు ÷ 25 kg ఆకు", amount: 0.12, in_tally: false, icon: sprout}
narration: |
  ఇప్పుడు అసలు టీ. ఒక కప్పులో టీ పొడికి 47 పైసలు అవుతది.
  Assam తోటల్లో ఆకు కోసే అక్కకి రోజు కూలి ₹280. ఆ రోజంతా దాదాపు 25 కిలోల ఆకు కోస్తది.
  అంటే మన కప్పు ఆకుకి, ఆ అక్కకి వచ్చేది కేవలం 12 పైసలు.

## Scene 8 — 12 పైసలు
visual: typographic
layout: big_stat
headline: "12 పైసలు"
sub: ఒక కప్పులో · ఆకు కోసిన అక్కకి
icon: leaf
beats:
  - {text: "పేపర్ కప్పు: 60 పైసలు", cue: పేపర్, style: tag}
narration: |
  చాయ్‌కి పేరు ఇచ్చిన ఆకు. కానీ దాన్ని కోసిన చేతికి 12 పైసలు.
  పేపర్ కప్పుకే దీనికంటే ఐదు రెట్లు ఎక్కువ పోతది.

## Scene 9 — ₹15 ఎవరికి ఎంత
visual: typographic
layout: waterfall
unit: ₹
decimals: 2
start: {label: మీ కప్పు, value: 15, icon: tea-glass}
steps:
  - {label: పాల రైతు, value: -3.15, icon: user, cue: రైతుకి}
  - {label: గ్యాస్, value: -1.55, icon: lpg-cylinder, cue: గ్యాస్‌కి}
  - {label: హెల్పర్, value: -1.50, icon: hand-helping, cue: హెల్పర్‌కి}
  - {label: డెయిరీ, value: -1.05, icon: truck, cue: డెయిరీకి}
  - {label: "అద్దె + కప్పు", value: -1.35, icon: store, cue: అద్దె}
  - {label: చెరకు రైతు, value: -0.28, icon: sugarcane, cue: చెరకు}
  - {label: "మిల్లు, టీ కంపెనీ", value: -0.43, icon: factory, cue: మిల్లుకి}
  - {label: ఆకు కోసిన అక్క, value: -0.12, icon: sprout, cue: అక్కకి}
end: {label: అన్న, value: 5.57, icon: tea-glass, cue: అన్నకి}
tally: {label: ₹15లో మిగిలేది, value: 5.57}
progress: "Split"
narration: |
  మొత్తం ₹15 ఎక్కడికి పోయిందో ఒక్కసారి చూద్దాం.
  పాల రైతుకి ₹3.15. గ్యాస్‌కి ₹1.55. హెల్పర్‌కి ₹1.50. డెయిరీకి ₹1.05.
  అద్దె, కప్పు కలిపి ఇంకో ₹1.35 పోతది. చెరకు రైతుకి 28 పైసలు, మిల్లుకి, టీ కంపెనీకి కలిపి 43 పైసలు వెళ్తాయి.
  ఆకు కోసిన అక్కకి 12 పైసలు. చివరికి అన్నకి మిగిలేది ₹5.57.

## Scene 10 — అన్న రోజు
visual: footage
image: "placeholder only, never generated (present-day shots are pinned stock video at gate 4)"
shots:
  - {query: "tea seller night street lights india"}
  - {query: "tea stall early morning dark"}
tally: {label: అన్నకి, value: 5.57}
calc:
  - {label: రోజుకి, expr: "400 × ₹5.57", amount: 2228, in_tally: false, icon: tea-glass}
  - {label: నెలకి, expr: "₹2,228 × 30", amount: 66840, in_tally: false, icon: calendar}
narration: |
  కప్పుకి ₹5.57 అంటే తక్కువ అనిపిస్తది. కానీ 400 కప్పులకి రోజుకి ₹2,228 అవుతది.
  నెలకి దాదాపు ₹67,000. బాగానే ఉంది కదా?
  కానీ దీనికోసం అన్న పొద్దున్న 5 నుంచి రాత్రి 9 దాకా, రోజుకి 16 గంటలు నిలబడతాడు.

## Scene 11 — అక్క రోజంతా vs అన్న 50 కప్పులు
visual: typographic
layout: bar_compare
style: extruded
bars:
  - {label: "అక్క · రోజంతా ఆకు కోస్తే", value: 280, unit: "₹{v}", icon: sprout, cue: రోజంతా}
  - {label: "అన్న · 50 కప్పులు అమ్మితే", value: 279, unit: "₹{v}", icon: tea-glass, cue: "50"}
narration: |
  ఇంకో లెక్క చూడండి. ఆ అక్క రోజంతా కష్టపడితే వచ్చేది ₹280.
  అంతే డబ్బు మన అన్నకి కేవలం 50 కప్పులు అమ్మితే వచ్చేస్తది. అంటే పొద్దున్న ఒక్క గంట rush చాలు.

## Scene 12 — పాల రేటు పెరిగితే
visual: typographic
layout: big_stat
headline: "−₹1,440"
sub: నెలకి · పాలు లీటర్‌కి ₹2 పెరిగితే
icon: milk
narration: |
  ఈ లెక్కలో అన్నిటికంటే పెద్ద ఖర్చు పాలే. పాల rate లీటర్‌కి ₹2 పెరిగితే, అన్న నెల లెక్కలో ₹1,440 పోతది.
  అందుకే పాల rate పెరిగిన ప్రతిసారి చాయ్ rate కూడా పెరుగుతది.

## Scene 13 — మళ్ళీ మా అన్న దగ్గర
visual: footage
image: "placeholder only, never generated (present-day shots are pinned stock video at gate 4)"
shots:
  - {query: "friends drinking chai street evening india"}
  - {query: "tea stall owner smiling serving"}
align: top
beats:
  - {text: "అంచనా", cue: అంచనాలు, style: stamp, place: top_band}
narration: |
  ఈసారి అన్నకి ₹15 ఇస్తుంటే గుర్తొచ్చింది. ఇందులో అన్నకి ₹5.57 మిగుల్తది, పాల రైతుకి ₹3.15 పోతది, ఆకు కోసిన అక్కకి 12 పైసలే.
  ఇవి మా అంచనాలు. పూర్తి లెక్కలు, sources description‌లో పెట్టాం.
  మీ ఏరియాలో కప్పు చాయ్ ఎంత? మీ టీ అన్న ఎన్ని గంటలు పని చేస్తాడు? కామెంట్‌లో చెప్పండి.
