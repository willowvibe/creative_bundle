---
title: ఆంధ్రలో ఏ జిల్లాకు ఏ ఫేమస్ ఫుడ్?
aspect_ratio: "9:16"
voice: elevenlabs:ATYMJR0SnaN1mSrsnZEi
voice_model: eleven_v4
voice_language: te
voice_pace: 1.1
narration_mode: per_scene
captions: {mode: sidecar}
design: dk_spice_night
target_seconds: 56
music_mood: bright playful indian folk percussion, light nadaswaram, upbeat, unobtrusive
pronunciations:
  "28": ఇరవై ఎనిమిది
  "GI": జీ ఐ
  "1891": పద్దెనిమిది వందల తొంభై ఒకటి
  "13": పదమూడు
---

<!--
v10 (2026-12-01): owner picked agy improvements 1, 2, 3, 6 + basics (review/agy_v9_issues_improvements_2026-12-01.md):
real-food hook at 0 s (3 Pexels clips, footage/), insider lines instead of the GI checklist (GI said once, badges
carry it), all 6 Rayalaseema districts, recap ending (15 of 28 filled → "మిగతా 13"), Telangana tease. v9 kept as
script-ap-short_v9.md.

Stage 2 draft (2026-11-26). Dish list: research.md draft 2 ("Recommendation for the Shorts").
Photos: pinned 2026-11-26 (photos/, credits in credits.md).
Wikimedia Commons for Tirupati laddu, Bandar laddu, pootharekulu, Kakinada kaja, Banganapalli
mango (all CC BY-SA, credit each one); free stock for chilli, coffee, fish curry, prawns, ragi.
Never `image_prompt` (no AI food). GI count = 6: Tirupati laddu, Banaganapalle mango, Guntur chilli,
Bandar laddu, Atreyapuram pootharekulu, Araku coffee. Kakinada kaja is NOT GI (applied 2020).
-->

## Scene 1 — Hook: real food, the question
visual: footage
shots:
  - {file: footage/hook_fish_claypot.mp4}   # Pexels 34991693, fish in a clay pot
  - {file: footage/hook_kadai_fry.mp4}      # Pexels 34705782, street kadai frying
  - {file: footage/hook_laddu_bowl.mp4}     # Pexels 8844427, laddus in a steel bowl
hook:
  seconds: 7.0   # pause-pinned word times: "28" 3.53 s
  beats:
    - {at: 0, headline: "\"మా ఊరి ఫుడ్డే బెస్ట్!\"", sub: "మా ఫ్రెండ్ వాదన"}
    - {at: 3.1, headline: "28 జిల్లాలు", sub: "10 ఫేమస్ ఫుడ్స్"}
narration: |
  మా ఫ్రెండ్ వాళ్ళ ఊరి ఫుడ్డే బెస్ట్ అన్నాడు. ఆంధ్రలో 28 జిల్లాలు ఉన్నాయి, మరి ఆ లిస్ట్ ఏంటో చూద్దాం.


## Scene 2 — South and Rayalaseema
visual: map
country: India
frame: full
bbox: [76.7, 12.6, 80.6, 16.3]
regions:
  - {state: Andhra Pradesh, color: "#F3DDA8", cue: తిరుపతి}
  - {district: Tirupati, cue: తిరుపతి, image: videos/2026-11-26/district-food-map/photos/tirupati_laddu.jpg}
  - {district: Sri Potti Sri Ramulu Nellore, cue: నెల్లూరు, image: videos/2026-11-26/district-food-map/photos/chepala_pulusu.jpg}
  - {district: Nandyal, cue: బనగానపల్లె, image: videos/2026-11-26/district-food-map/photos/banaganapalle_mango.jpg}
  - {district: Kurnool, color: "#A8452F", cue: రాయలసీమలో}
  - {district: YSR Kadapa, color: "#A8452F", cue: రాయలసీమలో}
  - {district: Anantapuramu, color: "#A8452F", cue: రాయలసీమలో, image: videos/2026-11-26/district-food-map/photos/ragi_sangati.jpg}
  - {district: Sri Sathya Sai, color: "#A8452F", cue: రాయలసీమలో}
  - {district: Annamayya, color: "#A8452F", cue: రాయలసీమలో}
  - {district: Chittoor, color: "#A8452F", cue: రాయలసీమలో}
zooms:
  - {to: "district:Tirupati", cue: తిరుపతి, min_span: 1.6}
  - {to: "district:Sri Potti Sri Ramulu Nellore", cue: నెల్లూరు, min_span: 1.8}
  - {to: "district:Nandyal", cue: బనగానపల్లె, min_span: 1.8}
  - {to: "district:YSR Kadapa", cue: రాయలసీమలో, min_span: 3.6}
cards:
  - {image: videos/2026-11-26/district-food-map/photos/tirupati_laddu.jpg, title: "1 · తిరుపతి లడ్డూ", badge: GI, cue: తిరుపతి}
  - {image: videos/2026-11-26/district-food-map/photos/chepala_pulusu.jpg, title: "2 · నెల్లూరు చేపల పులుసు", cue: నెల్లూరు}
  - {image: videos/2026-11-26/district-food-map/photos/banaganapalle_mango.jpg, title: "3 · బనగానపల్లె మామిడి", badge: GI, cue: బనగానపల్లె}
  - {image: videos/2026-11-26/district-food-map/photos/ragi_sangati.jpg, title: "4 · రాగి సంగటి + నాటుకోడి", cue: రాయలసీమలో}
narration: |
  తిరుపతి లడ్డూతో స్టార్ట్ చేద్దాం. నెల్లూరు చేపల పులుసులో పచ్చి మామిడి వేస్తారు.
  బనగానపల్లె మామిడికి సమ్మర్‌లో ఫుల్ డిమాండ్. రాయలసీమలో రాగి సంగటి, నాటుకోడి పులుసు combination అదిరిపోతుంది.


## Scene 3 — Krishna–Guntur–West Godavari
visual: map
country: India
frame: full
bbox: [79.4, 15.4, 82.1, 17.3]
regions:
  - {state: Andhra Pradesh, color: "#F3DDA8", cue: గుంటూరు}
  - {district: Guntur, cue: గుంటూరు, image: videos/2026-11-26/district-food-map/photos/guntur_chilli.jpg}
  - {district: Krishna, cue: బందరు, image: videos/2026-11-26/district-food-map/photos/bandar_laddu.jpg}
  - {district: West Godavari, cue: భీమవరం, image: videos/2026-11-26/district-food-map/photos/royyala_vepudu.jpg}
zooms:
  - {to: "district:Guntur", cue: గుంటూరు, min_span: 1.4}
  - {to: "district:Krishna", cue: బందరు, min_span: 1.4}
  - {to: "district:West Godavari", cue: భీమవరం, min_span: 1.4}
cards:
  - {image: videos/2026-11-26/district-food-map/photos/guntur_chilli.jpg, title: "5 · గుంటూరు మిర్చి", badge: GI, cue: గుంటూరు}
  - {image: videos/2026-11-26/district-food-map/photos/bandar_laddu.jpg, title: "6 · బందరు తొక్కుడు లడ్డూ", badge: GI, cue: బందరు}
  - {image: videos/2026-11-26/district-food-map/photos/royyala_vepudu.jpg, title: "7 · భీమవరం రొయ్యల వేపుడు", cue: భీమవరం}
narration: |
  గుంటూరు మిర్చి లేకపోతే కారమే ఉండదు. బందరు తొక్కుడు లడ్డూ ఫేమస్.
  భీమవరం రొయ్యల వేపుడు అస్సలు వదలొద్దు. నెల్లూరు పులుసా, లేక భీమవరం రొయ్యలా? మీ ఓటు దేనికి?


## Scene 4 — Godavari and the Araku hills
visual: map
country: India
frame: full
bbox: [81.3, 16.2, 83.7, 18.7]
regions:
  - {state: Andhra Pradesh, color: "#F3DDA8", cue: ఆత్రేయపురం}
  - {district: Dr. B.R. Ambedkar Konaseema, cue: ఆత్రేయపురం, image: videos/2026-11-26/district-food-map/photos/pootharekulu.jpg}
  - {district: Kakinada, cue: కాకినాడ, image: videos/2026-11-26/district-food-map/photos/kakinada_kaja.jpg}
  - {district: Alluri Sitharama Raju, cue: అరకు, image: videos/2026-11-26/district-food-map/photos/araku_coffee.jpg}
zooms:
  - {to: "district:Dr. B.R. Ambedkar Konaseema", cue: ఆత్రేయపురం, min_span: 1.2}
  - {to: "district:Kakinada", cue: కాకినాడ, min_span: 1.2}
  - {to: "district:Alluri Sitharama Raju", cue: అరకు, min_span: 2.0}
cards:
  - {image: videos/2026-11-26/district-food-map/photos/pootharekulu.jpg, title: "8 · ఆత్రేయపురం పూతరేకులు", badge: GI, cue: ఆత్రేయపురం}
  - {image: videos/2026-11-26/district-food-map/photos/kakinada_kaja.jpg, title: "9 · కాకినాడ కోటయ్య కాజా", cue: కాకినాడ}
  - {image: videos/2026-11-26/district-food-map/photos/araku_coffee.jpg, title: "10 · అరకు కాఫీ", badge: GI, cue: అరకు}
narration: |
  ఆత్రేయపురం పూతరేకులు పేపర్‌లా పలచగా చేస్తారు. కాకినాడ కోటయ్య కాజా 1891 నుంచి అదే టేస్ట్.
  అసలు అరకు కాఫీ పారిస్ దాకా వెళ్ళింది.


## Scene 5 — Recap: 13 districts still empty
visual: map
country: India
frame: full
bbox: [76.6, 12.5, 84.9, 20.0]
headline: మీ జిల్లా ఫుడ్ ఏది?
regions:
  - {state: Andhra Pradesh, color: "#F3DDA8", cue: పది}
  - {district: Tirupati, image: videos/2026-11-26/district-food-map/photos/tirupati_laddu.jpg, cue: పది}
  - {district: Sri Potti Sri Ramulu Nellore, image: videos/2026-11-26/district-food-map/photos/chepala_pulusu.jpg, cue: పది}
  - {district: Nandyal, image: videos/2026-11-26/district-food-map/photos/banaganapalle_mango.jpg, cue: పది}
  - {district: Anantapuramu, image: videos/2026-11-26/district-food-map/photos/ragi_sangati.jpg, cue: పది}
  - {district: Kurnool, color: "#A8452F", cue: పది}
  - {district: YSR Kadapa, color: "#A8452F", cue: పది}
  - {district: Sri Sathya Sai, color: "#A8452F", cue: పది}
  - {district: Annamayya, color: "#A8452F", cue: పది}
  - {district: Chittoor, color: "#A8452F", cue: పది}
  - {district: Guntur, image: videos/2026-11-26/district-food-map/photos/guntur_chilli.jpg, cue: పది}
  - {district: Krishna, image: videos/2026-11-26/district-food-map/photos/bandar_laddu.jpg, cue: పది}
  - {district: West Godavari, image: videos/2026-11-26/district-food-map/photos/royyala_vepudu.jpg, cue: పది}
  - {district: Dr. B.R. Ambedkar Konaseema, image: videos/2026-11-26/district-food-map/photos/pootharekulu.jpg, cue: పది}
  - {district: Kakinada, image: videos/2026-11-26/district-food-map/photos/kakinada_kaja.jpg, cue: పది}
  - {district: Alluri Sitharama Raju, image: videos/2026-11-26/district-food-map/photos/araku_coffee.jpg, cue: పది}
  - {state: Telangana, color: "#FFD34D", label: తెలంగాణ, cue: వచ్చే}
narration: |
  పది ఐటమ్స్‌లో ఆరింటికి GI ట్యాగ్ ఉంది. మిగతా 13 జిల్లాలు ఇంకా ఖాళీ.
  మీ జిల్లా ఫుడ్ కామెంట్ చేయండి, మా ఫ్రెండ్‌కి చూపిస్తా. వచ్చే వీడియోలో తెలంగాణ.
