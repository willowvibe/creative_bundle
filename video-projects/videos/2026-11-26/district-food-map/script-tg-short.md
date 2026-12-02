---
title: తెలంగాణలో ఏ జిల్లాకు ఏ ఫేమస్ ఫుడ్?
aspect_ratio: "9:16"
voice: elevenlabs:ATYMJR0SnaN1mSrsnZEi
voice_model: eleven_v4
voice_language: te
voice_pace: 1.1
narration_mode: per_scene
captions: {mode: sidecar}
design: dk_spice_night
target_seconds: 56
music_mood: bright playful indian folk percussion, dhol and light shehnai, upbeat, unobtrusive
pronunciations:
  "33": ముప్పై మూడు
  "GI": జీ ఐ
  "23": ఇరవై మూడు
---

<!--
Telangana Short, draft 1 (2026-12-01), first written under the spoken-Telugu + conversation-hook rules.
Same friend as the Andhra Short (callback). Dish list and sources: research.md "Telangana Short (draft 3)".
GI granted: haleem, Tandur red gram, Warangal chapata chilli (3). Applied: Balanagar custard apple, Armoor turmeric (2).
10 districts filled → 23 empty. 🟡 owner to confirm: Karimnagar sarva pindi, Adilabad jonna rotte. Photo gap: chapata chilli.
-->

## Scene 1 — Hook: the friend calls back
visual: footage
shots:
  - {file: footage/tg_hook_biryani_pot.mp4}   # Pexels 34705738, biryani in a steel pot
  - {file: footage/tg_hook_chai_filter.mp4}   # Pexels 40764758, street chai through a cloth filter
hook:
  seconds: 9.0   # pause-pinned word times: "33" 6.91 s
  beats:
    - {at: 0, headline: "తెలంగాణ = బిర్యానీ ఒక్కటేనా?", sub: "మా ఫ్రెండ్ ఛాలెంజ్"}
    - {at: 6.45, headline: "33 జిల్లాలు", sub: "10 ఫేమస్ ఫుడ్స్"}
narration: |
  తెలంగాణ అంటే బిర్యానీ ఒక్కటే కాదు రా అని, ఆంధ్రా వీడియో చూసి మా ఫ్రెండ్ ఫోన్ చేశాడు. సరే, 33 జిల్లాలు చూద్దాం.

## Scene 2 — Hyderabad and the south
visual: map
country: India
frame: full
bbox: [77.2, 16.2, 79.2, 17.9]
regions:
  - {state: Telangana, color: "#F3DDA8", cue: హైదరాబాద్}
  - {district: Hyderabad, cue: హలీంకి, image: videos/2026-11-26/district-food-map/photos/tg_haleem.jpg}
  - {district: Vikarabad, cue: తాండూర్, image: videos/2026-11-26/district-food-map/photos/tg_kandi_pappu.jpg}
  - {district: Mahabubnagar, cue: మహబూబ్‌నగర్, image: videos/2026-11-26/district-food-map/photos/tg_sitaphal.jpg}
zooms:
  - {to: "district:Hyderabad", cue: హలీంకి, min_span: 0.7}
  - {to: "district:Vikarabad", cue: తాండూర్, min_span: 1.6}
  - {to: "district:Mahabubnagar", cue: మహబూబ్‌నగర్, min_span: 1.8}
cards:
  - {image: videos/2026-11-26/district-food-map/photos/tg_haleem.jpg, title: "1 · హైదరాబాద్ హలీం", badge: GI, cue: హలీంకి}
  - {image: videos/2026-11-26/district-food-map/photos/tg_irani_chai.jpg, title: "2 · ఇరానీ చాయ్ + ఉస్మానియా బిస్కెట్", cue: ఇరానీ}
  - {image: videos/2026-11-26/district-food-map/photos/tg_kandi_pappu.jpg, title: "3 · తాండూర్ కంది పప్పు", badge: GI, cue: తాండూర్}
  - {image: videos/2026-11-26/district-food-map/photos/tg_sitaphal.jpg, title: "4 · బాలానగర్ సీతాఫలం", cue: మహబూబ్‌నగర్}
narration: |
  హైదరాబాద్ హలీంకి GI ఉంది. సాయంత్రం ఇరానీ చాయ్, ఉస్మానియా బిస్కెట్ ఉండాల్సిందే.
  తాండూర్ కంది పప్పుకీ GI ఉంది. మహబూబ్‌నగర్ బాలానగర్ సీతాఫలం, GI కోసం wait చేస్తోంది.

## Scene 3 — Yadadri, Warangal, Medaram
visual: map
country: India
frame: full
bbox: [78.6, 17.2, 80.7, 18.8]
regions:
  - {state: Telangana, color: "#F3DDA8", cue: యాదాద్రి}
  - {district: Yadadri Bhongiri, cue: యాదాద్రి, image: videos/2026-11-26/district-food-map/photos/tg_yadadri_laddu.jpg}
  - {district: Warangal (U), cue: వరంగల్, image: videos/2026-11-26/district-food-map/photos/tg_mirchi.jpg}
  - {district: Warangal (R), cue: వరంగల్, image: videos/2026-11-26/district-food-map/photos/tg_mirchi.jpg}
  - {district: Mulugu, cue: ములుగు, image: videos/2026-11-26/district-food-map/photos/tg_bellam.jpg}
zooms:
  - {to: "district:Yadadri Bhongiri", cue: యాదాద్రి, min_span: 1.8}
  - {to: "district:Warangal (U)", cue: వరంగల్, min_span: 2.0}
  - {to: "district:Mulugu", cue: ములుగు, min_span: 2.4}
cards:
  - {image: videos/2026-11-26/district-food-map/photos/tg_yadadri_laddu.jpg, title: "5 · యాదాద్రి లడ్డూ", cue: యాదాద్రి}
  - {image: videos/2026-11-26/district-food-map/photos/tg_mirchi.jpg, title: "6 · వరంగల్ చపాట మిర్చి", badge: GI, cue: వరంగల్}
  - {image: videos/2026-11-26/district-food-map/photos/tg_bellam.jpg, title: "7 · మేడారం బెల్లం", cue: ములుగు}
narration: |
  యాదాద్రి గుడిలో రోజుకి వేలల్లో లడ్డూలంట. వరంగల్ చపాట మిర్చి టమాటాలా గుండ్రంగా ఉంటది, దీనికీ GI.
  ములుగు మేడారం జాతరలో బెల్లమే నిలువెత్తు బంగారంగా ఇస్తారు.

## Scene 4 — Karimnagar, Nizamabad, Adilabad
visual: map
country: India
frame: full
bbox: [77.7, 18.1, 79.9, 19.95]
regions:
  - {state: Telangana, color: "#F3DDA8", cue: కరీంనగర్}
  - {district: Karimnagar, cue: కరీంనగర్, image: videos/2026-11-26/district-food-map/photos/tg_sarva_pindi.jpg}
  - {district: Nizamabad, cue: నిజామాబాద్, image: videos/2026-11-26/district-food-map/photos/tg_pasupu.jpg}
  - {district: Adilabad, cue: ఆదిలాబాద్, image: videos/2026-11-26/district-food-map/photos/tg_jonna_rotte.jpg}
zooms:
  - {to: "district:Karimnagar", cue: కరీంనగర్, min_span: 1.8}
  - {to: "district:Nizamabad", cue: నిజామాబాద్, min_span: 1.6}
  - {to: "district:Adilabad", cue: ఆదిలాబాద్, min_span: 2.0}
cards:
  - {image: videos/2026-11-26/district-food-map/photos/tg_sarva_pindi.jpg, title: "8 · కరీంనగర్ సర్వ పిండి", cue: కరీంనగర్}
  - {image: videos/2026-11-26/district-food-map/photos/tg_pasupu.jpg, title: "9 · ఆర్మూర్ పసుపు", cue: నిజామాబాద్}
  - {image: videos/2026-11-26/district-food-map/photos/tg_jonna_rotte.jpg, title: "10 · ఆదిలాబాద్ జొన్న రొట్టె", cue: ఆదిలాబాద్}
narration: |
  కరీంనగర్ వైపు సర్వ పిండి అదిరిపోతది. నిజామాబాద్ ఆర్మూర్ పసుపుకి GI అప్లై చేశారు.
  ఆదిలాబాద్ అంటే జొన్న రొట్టె, బోటి కూరతో.

## Scene 5 — Recap: 23 districts are yours
visual: map
country: India
frame: full
bbox: [77.0, 15.7, 81.5, 20.0]
headline: మీ జిల్లా ఫుడ్ ఏది?
regions:
  - {state: Telangana, color: "#F3DDA8", cue: మొత్తం}
  - {district: Hyderabad, image: videos/2026-11-26/district-food-map/photos/tg_haleem.jpg, cue: మొత్తం}
  - {district: Vikarabad, image: videos/2026-11-26/district-food-map/photos/tg_kandi_pappu.jpg, cue: మొత్తం}
  - {district: Mahabubnagar, image: videos/2026-11-26/district-food-map/photos/tg_sitaphal.jpg, cue: మొత్తం}
  - {district: Yadadri Bhongiri, image: videos/2026-11-26/district-food-map/photos/tg_yadadri_laddu.jpg, cue: మొత్తం}
  - {district: Warangal (U), image: videos/2026-11-26/district-food-map/photos/tg_mirchi.jpg, cue: మొత్తం}
  - {district: Warangal (R), image: videos/2026-11-26/district-food-map/photos/tg_mirchi.jpg, cue: మొత్తం}
  - {district: Mulugu, image: videos/2026-11-26/district-food-map/photos/tg_bellam.jpg, cue: మొత్తం}
  - {district: Karimnagar, image: videos/2026-11-26/district-food-map/photos/tg_sarva_pindi.jpg, cue: మొత్తం}
  - {district: Nizamabad, image: videos/2026-11-26/district-food-map/photos/tg_pasupu.jpg, cue: మొత్తం}
  - {district: Adilabad, image: videos/2026-11-26/district-food-map/photos/tg_jonna_rotte.jpg, cue: మొత్తం}
narration: |
  మొత్తం మూడింటికి GI, రెండు లైన్‌లో ఉన్నాయి. మిగతా 23 జిల్లాలు మీరే చెప్పాలి.
  ఆంధ్రా ఫుడ్డా, తెలంగాణ ఫుడ్డా? కామెంట్ చేయండి, మా ఫ్రెండ్ wait చేస్తున్నాడు.
