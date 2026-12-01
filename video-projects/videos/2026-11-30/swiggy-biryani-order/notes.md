# Biryani — gate 1 notes (2026-11-30)

Started from the 26 Nov trend scan's runner-up "biryani centre economics". Rechecked YouTube on 2026-11-30
(`yt-scan-2026-11-30.json`, 6 queries, uploads since 2025-06, ordered by views).

## Demand: strong

- Telugu biryani-business Shorts: "My investment for Biryani shop" 6.6M (39×); chefkiranvlogs biryani/fast-food
  training 31.4M and 8.1M; "The Woman Who Cooked 500 KG Biryani" (Telugu story) 8.6M (523×).
- Delivery apps in Telugu: "Swiggy or Zomato – which one wins" (SimpleGhar Telugu) 48.9M; "Reality of
  Swiggy & Zomato" (Telugu podcast Short) 1.6M.

## The original angle is taken

- **Nihar Explains | Telugu, "Biryani Point Business: How Much Does the Owner Really Keep?"**
  (`KdriR_nwXi8`, 2026-11-10, 8:52, 1.02M views, 60×). Same structure as our tiffin teardown: ₹99 plate,
  a day at the cash box, chicken/basmati/LPG/staff/rent/parcels/app commission/GST, month, break-even,
  Karthika Masam, small town, Sunday home model. Same sources as ours (Goodreturns LPG, Hyperpure).
- Money Code (Hindi) "Economics of ₹100 chicken biryani" 728K, 2026-10-27.

A "biryani centre owner keeps how much" video now would be a copy of a 20-day-old Telugu hit.

## Open angles (no Telugu long-form found)

| Angle | Evidence | Notes |
|---|---|---|
| **A. Swiggy/Zomato ₹300 biryani order: who gets how much?** | Telugu delivery-app Shorts 1.6M–48.9M; Nihar covers commission as one line only | One order's bill split: app menu mark-up, commission 18–30%, GST, platform/delivery fees, restaurant-funded discounts, ads, packaging, rider pay. Waterfall fits our engine. Recommended |
| B. ₹70,000 crore "biryani billing" tax probe | Mint 562K (English); Telugu coverage only news clips (TV9 4.6K) and small channels | Published facts only; allegation/legal care; more news than food |
| C. Hyderabadi biryani history | Only recipe Shorts rank; no Telugu history explainer found | History lane; illustrated AI allowed for past scenes |

Gate 1 waits for the owner's pick.

## Status (2026-11-30, paused by owner)

- Gate 1: owner picked angle A (Swiggy order split). Folder renamed from `biryani-centre-teardown`.
- Gate 2: `research.md` (16 sourced figures), `tally.py` + 20 tests. Owner keeps ₹24 of ₹351; dine-in ₹90;
  ₹40 coupon → −₹5; break-even 131 plates/day; Swiggy profit 3.4% of GOV (≈ ₹12).
- Gate 3: `script.md`, 14 scenes, ~410 words ≈ 4.6 min; loads in `ve`; all 10 chart scenes test-render.
- Gate 5: Sarvam read (`review/narration_check.md`, 13 flagged, 11 applied); owner approved ("Yes, start the
  shot plan").
- **Resume at gate 4:** search Pexels/Pixabay for the 10 `query:` shots (scenes 1, 4, 5, 7), contact sheet
  per shot, pin picks as `file:` in `footage/`, save the shot-vs-line sheet. Then gate 6 (voice etc.).
- Weakest inputs to firm up if possible: commission 22%, delivery fee ₹30, rider ₹50, menu ₹260, fixed costs.

## agy script QA (2026-11-30, gemini-4-hydrogen-high, after Sarvam) — to fix when resuming

All five checked against script.md and confirmed (`review/agy_script_review.json`):
1. Scene 7 says "నాలుగు లక్షలు" but the card shows ₹4,15,000 ÷ 7,500 — say "నాలుగు లక్షల పదిహేను వేలు", "నెలకి 7,500 ప్లేట్లు".
2. Pronunciations end in "రూపాయలు" — before a noun Telugu needs "రూపాయల": "₹40 కూపన్", "₹40 తగ్గింపు",
   "₹5 నష్టం", "₹351 బిర్యానీలో". Write those in words or add phrase-level pronunciations; add "2024".
3. GST inside platform (₹17.58) and delivery (₹30) fees is never shown, so scene 8's ₹31 doesn't add up
   from scenes 4–5 — label them "(GST సహా)".
4. Scene 9: 3.4% is Adjusted EBITDA, not net profit — say "నిర్వహణ లాభం" next to the owner's "నెట్ లాభం".
5. Scene 10: "కొన్ని శాతాలు మారితే" (Sarvam's own rewrite) → "కమిషన్ కొద్దిగా మారితేనే".

## Resumed 2026-11-30 (evening)

- agy script fixes applied (5/5) + agy round 2 on research/calcs/script (Multi-CLI): ₹63తోనే glued suffix,
  calc paise (GST row 14.45), estimates said with సుమారు, rider (అంచనా). Sarvam delta read applied 4 hints.
  Dry run clean, $0.665. `review/agy_research_calcs_script_2026-11-30.md`.
- **Open before upload:** research.md F3 notification text, F5/F16 citations, F13 date (agy, low).
- Gate 4 DONE: all 10 shots pinned as `file:` (s4_1 QR stall owner-approved; s7_1 hand-drawn toon; s7_1 before s7_0).

## Render (2026-11-30, job `swiggy-biryani-v1`)

- v1 $0.41 → QA cues FAIL + frame/agy findings (`review/agy_render_v1_2026-11-30.md`); v2 +$0.0335 (scene 8 voice);
  v3 $0 (cue only). Total spend **$0.445**. Older cuts kept in outputs as `final_v1_…`, `final_v2_…`.
- Final (v4, scene 4 label fix, $0): `swiggy-biryani-order.mp4` (5:17, −14.0 LUFS, 1080p), `_share_720p.mp4`, `.te.srt`. QA all PASS except
  `duration` (316.6 s vs 250 target; owner rule 3–5 min).
- Owner 2026-11-30: keep 5:17 (length accepted). Next: watch with sound sign-off; research.md F3/F5/F13/F16; thumbnail; publish.yaml.

## v4 → v6 (2026-12-01, $0 each)

- v4 agy: SRT/cue drift +0.45 s by scene 14 (engine fix video-editor f47b388) and ANGKAS jersey in s1_3 (swapped
  for pexels 37051014, a cook stirring a big pot; owner later said brands in stock are fine).
- v5 agy pass; low: 18% bar early → 22% bar cue "₹37". v6 agy pass. **Final = v6** (5:16, −14.0 LUFS), in this folder.
- Total spend still $0.448. Owner rules added: agy QA on every version; brands in stock are fine.
- Open: research.md F3/F5/F13/F16, thumbnail, publish.yaml, upload. Text-animation pilot waits on the engine branch.

## Text animations + English labels → v11 final (2026-12-01, $0 each)

- Engine branch merged (video-editor 13e499f) + fixes found on this video: beats_overlay (94dba5b), headline rule
  vs Telugu descenders + stamp padding (15185d7), calc card aligned columns (08645df).
- Script: beats in scenes 2, 4, 7, 8, 9, 12, 14; scene 13 focus + highlight; all calc/chart/tally/tag text English,
  Telugu only for hook, headlines, punchline pills/stamps, end card incl. its CTA sub-line (owner rule, confirmed).
- v7–v11 each got an agy pass (v9 superseded by owner feedback). **Final = v11** (5:16, −14.0 LUFS), in this
  folder; total spend still $0.448. Open: research F3/F5/F13/F16, thumbnail, publish.yaml, upload.
