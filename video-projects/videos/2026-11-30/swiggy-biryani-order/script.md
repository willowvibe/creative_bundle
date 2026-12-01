---
title: Swiggyలో ₹351 బిర్యానీ — హోటల్‌కి మిగిలేది ఎంత?
aspect_ratio: "16:9"
voice: elevenlabs:ATYMJR0SnaN1mSrsnZEi
voice_model: eleven_v4
voice_language: te
voice_pace: 1.0
narration_mode: per_scene
design: cream_editorial
target_seconds: 250   # 3–5 min rule (owner, 2026-11-30)
music_mood: light hyderabadi street evening, soft tabla, unobtrusive
reuse_threshold: 0.30
ai_label: AI చిత్రం
captions: {mode: sidecar}
progress: ["Your bill", "App cut", "Costs", "Kept"]
pronunciations:
  "₹351": మూడు వందల యాభై ఒక్క రూపాయలు
  "₹289": రెండు వందల ఎనభై తొమ్మిది రూపాయలు
  "₹260": రెండు వందల అరవై రూపాయలు
  "₹207": రెండు వందల ఏడు రూపాయలు
  "₹114": నూట పద్నాలుగు రూపాయలు
  "₹113": నూట పదమూడు రూపాయలు
  "₹90": తొంభై రూపాయలు
  "₹63": అరవై మూడు రూపాయలు
  "₹64": అరవై నాలుగు రూపాయలు
  "₹56": యాభై ఆరు రూపాయలు
  "₹55": యాభై ఐదు రూపాయలు
  "₹50": యాభై రూపాయలు
  "₹40": నలభై రూపాయలు
  "₹37": ముప్పై ఏడు రూపాయలు
  "₹31": ముప్పై ఒక్క రూపాయలు
  "₹30": ముప్పై రూపాయలు
  "₹24": ఇరవై నాలుగు రూపాయలు
  "₹17.58": పదిహేడు రూపాయల యాభై ఎనిమిది పైసలు
  "₹16": పదహారు రూపాయలు
  "₹14": పద్నాలుగు రూపాయలు
  "₹13": పదమూడు రూపాయలు
  "₹12": పన్నెండు రూపాయలు
  "₹11": పదకొండు రూపాయలు
  "₹7": ఏడు రూపాయలు
  "₹5": ఐదు రూపాయలు
  "₹2": రెండు రూపాయలు
  "₹280": రెండు వందల ఎనభై రూపాయలు
  "₹100": వంద రూపాయలు
  "₹3.8 లక్షలు": మూడు లక్షల ఎనభై వేలు
  "9.3 కోట్ల": తొమ్మిది కోట్ల ముప్పై లక్షల
  "22%": ఇరవై రెండు శాతం
  "18%": పద్దెనిమిది శాతం
  "25%": ఇరవై ఐదు శాతం
  "11%": పదకొండు శాతం
  "3.4%": మూడు పాయింట్ నాలుగు శాతం
  "2%": రెండు శాతం
  "5%": ఐదు శాతం
  "200": రెండు వందల
  "160": నూట అరవై
  "250": రెండు వందల యాభై
  "150": నూట యాభై
  "131": నూట ముప్పై ఒక్క
  "100": వంద
  "2023": రెండు వేల ఇరవై మూడు
  "2025": రెండు వేల ఇరవై ఐదు
  "2024": రెండు వేల ఇరవై నాలుగు
---

<!--
Every figure comes from `python3 tally.py --table` (research.md, checked 2026-11-30). Display rounds to the
rupee: app price 289 (menus list whole rupees), customer pays 351.03 → ₹351, payout 207.16 → ₹207,
owner 23.62 → ₹24, dine-in 90.47 → ₹90, month ₹3,77,7xx → "సుమారు ₹3.8 లక్షలు".
Estimates (dine-in price, commission rate, delivery fee, rider pay, costs) are said as అంచనా / సుమారు.
Gate 4 done 2026-11-30: every shot pinned as `file:` (credits in footage/picks.json); s7_1 is a hand-drawn toon
(footage/s7_1_parcel_toon.html); s4_1 shows stall text + QR branding, approved by the owner.
-->

## Scene 1 — మీ బిల్లు
visual: footage
shots:
  - {file: footage/s1_0.mp4}
  - {file: footage/s1_1.mp4}
  - {file: footage/s1_2.mp4}
  - {file: footage/s1_3.mp4}
image: a steaming biryani handi being opened in a Hyderabad restaurant kitchen, documentary photo
hook:
  seconds: 12   # cap; hook line ends 13.6 s (v1 word times)
  beats:
    - {at: 0, headline: "₹351", sub: "ఒక Swiggy బిర్యానీ"}
    - {at: 5.6, headline: "హోటల్‌కి ఎంత?", sub: "Swiggyకి ఎంత? ప్రభుత్వానికి ఎంత?"}
    - {at: 9.7, headline: "యజమానికి మిగిలేది…", sub: "ఒక నంబర్ అనుకోండి"}
narration: |
  Swiggyలో ఒక చికెన్ బిర్యానీ. మీరు కట్టేది ₹351.
  ఇందులో హోటల్‌కి ఎంత, Swiggyకి ఎంత, ప్రభుత్వానికి ఎంత?
  యజమానికి చివరికి మిగిలేది ఎంత — ఒక నంబర్ అనుకోండి.

## Scene 2 — ప్రతి సెకనుకి మూడు
visual: typographic
layout: big_stat
headline: "9.3 కోట్లు"
sub: Swiggy 2025 · biryani orders across India
beats:   # text animations (agy engagement #1, #8)
  - {text: "3 every second", cue: సెకనుకి, style: tag}
  - {text: "#1 for 10 years", cue: పదో, style: tag}
  - {text: "Hyderabad 18%", cue: హైదరాబాద్, style: tag}
  - {text: "₹40 కూపన్ · చివర్లో", cue: కూపన్}
narration: |
  ముందు ఒక విషయం. 2025లో Swiggyలో దేశమంతా 9.3 కోట్ల బిర్యానీలు ఆర్డర్ అయ్యాయి.
  ప్రతి సెకనుకి మూడు. వరుసగా పదో ఏడాది కూడా నంబర్ వన్.
  అందులో ప్రతి వందలో పద్దెనిమిది హైదరాబాద్ నుంచే.
  చివర్లో, ఒక నలభై రూపాయల కూపన్ ఈ లెక్కని ఎలా తలకిందులు చేస్తుందో చూద్దాం.

## Scene 3 — యాప్ ధర vs హోటల్ ధర
visual: typographic
layout: bar_compare
style: extruded
bars:
  - {label: Hotel menu, value: 260, unit: "₹{v}", cue: మెనూలో}
  - {label: On the app, value: 289, unit: "₹{v}", cue: యాప్‌లో}
progress: "Your bill"
narration: |
  మొదటి ట్రిక్ మెనూలోనే దాగి ఉంది. హోటల్ మెనూలో ఈ బిర్యానీ ₹260 అనుకుందాం.
  యాప్‌లో అదే బిర్యానీ ₹289. 2024లో ఒక సర్వే ప్రకారం, పది హోటళ్లలో ఎనిమిది యాప్‌లో ధర పెంచుతాయి.
  సగటున 11% ఎక్కువ.

## Scene 4 — మీ బిల్లు
visual: footage
shots:
  - {file: footage/s4_0.mp4}
  - {file: footage/s4_1.mp4}
image: a hand-held phone showing a food order on a cafe table, documentary photo, no readable text
tally: {label: Your bill, value: 351}
calc:
  - {label: Biryani, expr: "₹289", amount: 289}
  - {label: GST 5%, expr: "₹289 × 0.05", amount: 14.45}
  - {label: Platform fee (incl. GST), expr: "₹17.58", amount: 17.58}
  - {label: "Delivery fee (incl. GST, est.)", expr: "₹30", amount: 30}
beats:   # agy #9
  - {text: "₹2 → ₹17.58", cue: కేవలం, style: counter, sub: "2023 → now"}
narration: |
  ఇప్పుడు మీ బిల్లు. బిర్యానీ ₹289. దానిపై GST 5%, అంటే సుమారు ₹14.
  Swiggy ప్లాట్‌ఫామ్ ఫీజు ₹17.58. 2023లో ఈ ఫీజు కేవలం ₹2 ఉండేది.
  డెలివరీ ఫీజు సుమారు ₹30. ఈ రెండు ఫీజుల్లోనూ GST కలిసే ఉంది. మొత్తం ₹351.

## Scene 5 — Swiggy కోత
visual: footage
shots:
  - {file: footage/s5_0.mp4}
  - {file: footage/s5_1.mp4}
image: a small Hyderabad restaurant counter with parcels waiting, documentary photo
tally: {label: Left, value: 207}
progress: "App cut"
calc:
  - {label: GST + fees, expr: "₹14.45 + ₹17.58 + ₹30", amount: -62}
  - {label: Commission 22% (est.), expr: "₹289 × 0.22", amount: -64}
  - {label: GST on commission, expr: "₹63.58 × 0.18", amount: -11}
  - {label: Payment fee + GST, expr: "₹289 × 0.02 × 1.18", amount: -7}
narration: |
  ఇందులో GST, ఫీజులు — Swiggyకి, ప్రభుత్వానికి వెళ్తాయి. మిగిలిన ₹289 కూడా మొత్తం హోటల్‌కి వెళ్లదు. Swiggy కమిషన్ తీసుకుంటుంది — సుమారు 22%, అంటే ₹64.
  ఆ కమిషన్‌పై 18% GST, ఇంకో ₹11. ఆన్‌లైన్ పేమెంట్ ఫీజు 2%, GSTతో కలిపి ₹7.
  హోటల్ చేతికి వచ్చేది ₹207.

## Scene 6 — ఒక ప్లేట్ ఖర్చు
visual: typographic
layout: donut
unit: ₹
parts:
  - {label: Chicken, value: 56, cue: చికెన్}
  - {label: Basmati, value: 16, cue: బాస్మతి}
  - {label: "Oil, ghee, masala", value: 22, cue: నూనె}
  - {label: "Salan, raita", value: 10, cue: సాలన్}
  - {label: "Gas, wastage", value: 10, cue: గ్యాస్}
center: {value: 114, label: per plate}
tally: {label: Hotel gets, value: 207}
progress: "Costs"
narration: |
  ఇప్పుడు హోటల్ ఖర్చు. 200 గ్రాముల చికెన్, కిలో ₹280 — ₹56.
  160 గ్రాముల బాస్మతి, ₹16. నూనె, నెయ్యి, ఉల్లిపాయ, పెరుగు, మసాలా.
  మిర్చీ కా సాలన్, రైతా. గ్యాస్, కొంచెం వృథా. ఒక ప్లేట్‌కి సుమారు ₹114.

## Scene 7 — అద్దె, జీతాలు, పార్సెల్
visual: footage
shots:
  - {file: footage/s7_1.png}   # hand-drawn toon (owner 2026-11-30), not AI; parcel line comes first
  - {file: footage/s7_0.mp4}
image: cooks working in a busy Indian restaurant kitchen, documentary photo
tally: {label: Left, value: 24}
calc:
  - {label: Plate cost, expr: "₹114", amount: -114}
  - {label: Parcel box, expr: "₹14", amount: -14}
  - {label: "Rent, wages, power", expr: "₹4,15,000 ÷ 7,500 plates", amount: -55}
beats:   # agy #5; bottom_right = the empty counter, off the toon
  - {text: "Rent", cue: అద్దె, style: tag, place: bottom_right}
  - {text: "Wages", cue: జీతాలు, style: tag, place: bottom_right}
  - {text: "Power", cue: కరెంట్, style: tag, place: bottom_right}
  - {text: "₹4.15 lakh / month", cue: లక్షల, sub: "estimate", place: bottom_right}
narration: |
  బాక్స్, కప్పులు, కవర్ — పార్సెల్‌కి సుమారు ₹14.
  ఇంకా అద్దె, వంటవాళ్ల జీతాలు, కరెంట్, యజమాని సొంత జీతం. నెలకి సుమారు నాలుగు లక్షల పదిహేను వేలు.
  రోజుకి 250 ప్లేట్లు, అంటే నెలకి ఏడు వేల ఐదు వందల ప్లేట్లు. ఒక్కో ప్లేట్‌పై సుమారు ₹55 పడుతుంది.
  అన్నీ పోగా, ఈ ఆర్డర్‌పై యజమానికి మిగిలే నెట్ లాభం — ₹24.

## Scene 8 — ₹351 ఎక్కడికి వెళ్లింది
visual: typographic
layout: waterfall
style: isometric
unit: ₹
start: {label: Your bill, value: 351}
steps:
  - {label: Food cost, value: -114, cue: వంటకే}
  - {label: Swiggy, value: -63, cue: మిగతా}
  - {label: Rider (est.), value: -50, cue: రైడర్}
  - {label: "Rent, wages", value: -55, cue: అద్దె}
  - {label: Parcel, value: -14, cue: పార్సెల్‌కి}
  - {label: Govt GST, value: -31, cue: ప్రభుత్వానికి}
end: {label: Owner, value: 24, cue: యజమానికి}
tally: {label: Owner keeps, value: 24}
progress: "Kept"
beats_overlay: true   # keep the waterfall full size (bottom-left corner is empty)
beats:   # agy #4 (punchline)
  - {text: "₹24 < ₹50 rider", cue: కంటే, style: tag, place: bottom_left}
  - {text: "₹24 < ₹31 GST", cue: ప్రభుత్వం, style: tag, place: bottom_left}
narration: |
  మొత్తం ₹351 ఎక్కడికి వెళ్లిందో చూద్దాం. అత్యధికం వంటకే — ₹114.
  Swiggyకి సుమారు ₹113. అందులో సుమారు ₹50 రైడర్‌కి, మిగతా ₹63 Swiggyకి.
  అద్దె, జీతాలకి సుమారు ₹55, పార్సెల్‌కి ఇంకో ₹14 పోతాయి.
  ప్రభుత్వానికి అన్ని GSTలు కలిపి ₹31. యజమానికి — ₹24.
  రైడర్ కంటే తక్కువ. ప్రభుత్వం కంటే తక్కువ.

## Scene 9 — Swiggy బాగా సంపాదిస్తుందా?
visual: typographic
layout: big_stat
headline: "3.4%"
sub: Swiggy food delivery · Adj. EBITDA · Jul–Sep 2026
beats:   # agy #7, #3
  - {text: "All from ₹63", cue: రూపాయలతోనే, style: tag}
  - {text: "App · support · offers · ads", cue: ప్రకటనలు, style: tag}
  - {text: "మన ఆర్డర్‌పై ≈ ₹12 మాత్రమే", cue: "₹12."}
narration: |
  అయితే Swiggy బాగా సంపాదిస్తుందా? ఆ అరవై మూడు రూపాయలతోనే యాప్, సపోర్ట్, ఆఫర్లు, ప్రకటనలు అన్నీ నడవాలి.
  Swiggy సొంత లెక్కల ప్రకారం, ఫుడ్ డెలివరీలో ఆపరేటింగ్ లాభం ఆర్డర్ విలువలో 3.4% మాత్రమే.
  అంటే మన ఆర్డర్‌పై సుమారు ₹12. ఎవరూ దోచుకోవడం లేదు — మీ ₹351 అందరికీ ముక్కలైపోతుంది.

## Scene 10 — కమిషన్ ఒక్కటే మారితే
visual: typographic
layout: bar_compare
style: extruded
bars:
  - {label: Commission 18%, value: 37, unit: "₹{v}", cue: "18%"}
  - {label: Commission 22%, value: 24, unit: "₹{v}", cue: "₹37"}
  - {label: Commission 25%, value: 13, unit: "₹{v}", cue: "25%"}
narration: |
  అసలు ఆట కమిషన్‌లో ఉంది. కమిషన్ 18% అయితే యజమానికి ₹37.
  25% అయితే ₹13 మాత్రమే. కమిషన్ కొద్దిగా మారితేనే, యజమాని లాభం సగానికి పైగా మారిపోతుంది.


## Scene 11 — హోటల్‌లో తింటే
visual: typographic
layout: bar_compare
style: extruded
bars:
  - {label: Swiggy order, value: 24, unit: "₹{v}", cue: Swiggy}
  - {label: Dine-in, value: 90, unit: "₹{v}", cue: "₹90"}
narration: |
  ఇప్పుడు అదే బిర్యానీ, హోటల్‌లోనే తింటే? ధర ₹260, కమిషన్ లేదు, పార్సెల్ లేదు.
  యజమానికి మిగిలేది సుమారు ₹90. Swiggy ఆర్డర్ కంటే దాదాపు నాలుగు రెట్లు.

## Scene 12 — ₹40 కూపన్
visual: typographic
layout: waterfall
unit: ₹
start: {label: No coupon, value: 24}
steps:
  - {label: ₹40 coupon, value: -40, cue: తగ్గితే}
  - {label: Lower commission, value: 11, cue: కమిషన్}
end: {label: Owner, value: -5, cue: నష్టం}
beats_overlay: true   # keep the waterfall full size
beats:   # agy #2 (punchline)
  - {text: "నష్టం", cue: నష్టం, style: stamp, place: bottom_right}
narration: |
  ఇప్పుడు మొదట్లో చెప్పిన కూపన్. "నలభై రూపాయల తగ్గింపు" — ఆ ఆఫర్ చాలాసార్లు హోటలే భరిస్తుంది.
  ₹40 తగ్గితే, కమిషన్ కొంచెం తగ్గుతుంది, కానీ ఖర్చులు అలాగే ఉంటాయి.
  యజమానికి ₹24 కాదు — ఐదు రూపాయల నష్టం. అందుకే యాప్‌లో ధరలు ముందే పెరిగి ఉంటాయి.

## Scene 13 — నెల లెక్క
visual: typographic
layout: sequence
focus: true   # agy #6: dim earlier items
steps:
  - {label: "250 plates a day · 150 app + 100 dine-in", cue: "250"}
  - {label: "Break-even · 131 plates a day", cue: "131"}
  - {label: "≈ ₹3.8 lakh a month", cue: నెలకి}
  - {label: "60% of orders from the app · only 28% of profit", cue: ఆర్డర్లలో, highlight: ["60%", "28%"]}
narration: |
  మొత్తం హోటల్ చూద్దాం. రోజుకి 250 ప్లేట్లు — 150 యాప్‌లో, 100 హోటల్‌లో.
  రోజుకి 131 ప్లేట్లు దాటితేనే లాభం మొదలవుతుంది. నెలకి సుమారు ₹3.8 లక్షలు మిగులుతాయి — ఇది కూడా అంచనానే.
  కానీ ఆర్డర్లలో అరవై శాతం యాప్ నుంచి వచ్చినా, లాభంలో యాప్ వాటా ఇరవై ఎనిమిది శాతమే.

## Scene 14 — మీ బిల్లు, ఒక ప్రశ్న
visual: typographic
layout: big_stat
align: top   # keep the lower 60% clear for YouTube end-screen cards
headline: ఫీజులు ఎంత?
sub: మీ చివరి బిల్లు · కామెంట్‌లో చెప్పండి
beats:   # agy #10
  - {text: "అంచనా", cue: అంచనాలు., style: stamp, place: top_band}
  - {text: "తర్వాత: తెలంగాణ ఫుడ్", cue: వచ్చే, place: top_band}
narration: |
  కాబట్టి మూడు వందల యాభై ఒక్క రూపాయల బిర్యానీలో యజమానికి మిగిలేది సుమారు ₹24 మాత్రమే. అత్యధికం వంటకే పోతుంది, తర్వాత Swiggyకి, రైడర్‌కి.
  ఇవి మా అంచనాలు. పూర్తి లెక్కలు, సోర్సెస్ డిస్క్రిప్షన్‌లో ఉన్నాయి.
  మీరు చివరిగా ఆర్డర్ చేసిన బిర్యానీ బిల్లు ఎంత? ఫీజులే ఎంత పడ్డాయి? కామెంట్‌లో చెప్పండి.
  వచ్చే వీడియోలో తెలంగాణలో ఏ జిల్లాకు ఏ ఫేమస్ ఫుడ్ అనేది చూద్దాం.
