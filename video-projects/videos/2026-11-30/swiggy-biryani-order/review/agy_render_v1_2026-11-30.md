# Render v1 review (2026-11-30) — QA gates, Claude frame review, agy (Multi-CLI)

v1: 5:11, −14.0 LUFS, $0.41 of $0.41. QA: all PASS except `cues`.

| Where | Finding | Source | Checked | Fix in script |
|---|---|---|---|---|
| sc 6, 8, 10 | donut/waterfall/22% bar items with no spoken cue show early | QA cues FAIL | CONFIRMED (frames 113 s, 169 s, 217 s) | cues added; scene 8 now says rent + parcel (one new sentence, Sarvam-read), steps in spoken order |
| end card | headline runs off the right edge (safe_area passed) | Claude | CONFIRMED | "ఫీజులు ఎంత?" + sub "మీ చివరి బిల్లు · కామెంట్‌లో చెప్పండి" |
| sc 5 calc row 1 | label + expr wrap and cut | Claude | CONFIRMED | label "GST + ఫీజులు" |
| 0:10–0:13 | hook overlay ends at 10 s while the hook line runs to 13.6 s | agy | CONFIRMED (word times) | hook 12 s (cap), beats at 0 / 5.6 / 9.7 |
| sc 5, 7 tally | label is the end state while chip still shows the old value (₹351 "హోటల్ చేతికి") | agy | CONFIRMED (chip counts after last calc row) | label "మిగిలింది" in 5 and 7 |
| sc 12 tally | −₹5 at the cut; delta −₹95 vs scene 11's ₹90 | agy | CONFIRMED (chip counts from last tally) | tallies removed from 11 and 12 |
| sc 11 | ₹90 bar ~6 s before it is spoken | agy | CONFIRMED | cue "₹90" |
| sc 13 | bullet 4 cue "యాప్" fires on sentence 1 | agy | CONFIRMED | cue "ఆర్డర్లలో" |
| sc 2, 9 | big_stat held ~21 s, number before spoken; "18%" orphan | agy | true, design | not changed (big_stat has no cue) |
| sc 4 tally | ₹351 at scene start | agy | ₹351 already said in scene 1 | kept |
| sc 7 | toon held 15 s into the rent line (even split) | agy | true | kept for now |
| 0:14 | swoosh + hit overlap (lint) | QA lint | — | not changed |
| length | 5:11 vs 4:10 target / 3–5 min rule | Claude | true | owner call |

## v2 (same job, $0.0335 actual: scene 8 narration only)

QA: all PASS except `duration` (316.6 s vs 250). Claude frame check: every v1 fix landed. agy v2: all v1 rows
"landed"; two new claims:
- 2:48 Swiggy −₹63 step fires on the first "Swiggy" (before రైడర్) — CONFIRMED (frame 169 s) → cue "మిగతా", v3.
- 2:56 new sentence "sounds like a spliced Sarvam voice" — WRONG: scene 8 is one ElevenLabs take; measured −14.6 LUFS
  vs −13.4/−13.9 neighbours, centroid 2250 Hz vs 2131–2288 Hz. Normal variation.

## v3 final agy review (2026-11-30)

- Swiggy step fix confirmed (rider −₹50 at 2:53.0, Swiggy −₹63 at 2:53.5 on "మిగతా"). Start/end clean.
- NEW, CONFIRMED (frame 80 s): scene 4 calc row 3 wraps "(2023లో ₹2)" under the row and clips it → drop it from
  the label (narration already says the ₹2 fact). Not yet re-rendered.
- v4 (2026-11-30): label shortened to "ప్లాట్‌ఫామ్ ఫీజు · GST సహా"; frame 80 s shows all four rows clean; $0 spend.
  Text animations: not done with `hook:` beats (fixed 38%-height card would cover big_stat headlines, the scene 7
  toon and the end-screen zone) → engine plan `video-editor/docs/plans/2026-11-30-cue-text-animations.md`.

## v4 agy review (2026-12-01)

- Scene 4 calc rows clean (landed).
- SRT/cue drift — CONFIRMED: speech resumes 288.27 s, SRT cue 101 at 288.72 s (+0.45 s); "శాతమే." cue sits in the
  pause. Cause: per-scene offsets used MP3 header lengths (each clip decodes 0.03–0.045 s shorter). Engine fix
  video-editor f47b388 (decoded lengths + regression test). Also shifts chart cues in later scenes.
- s1_3 "ANGKAS SANGGA PARTNER" jersey (Philippine ride-hailing) — CONFIRMED on clip frames 0–9 s → replaced with
  pexels 37051014 (cook stirring a big pot, Indian street, no text).
- → v5 render.

## v5 agy review (2026-12-01) — verdict pass

- Drift fix landed: SRT starts vs speech onsets +0.02 / +0.04 / +0.04 / +0.06 / +0.02 s at 0:14, 1:21, 2:40, 3:51, 4:48
  (v4: up to +0.45 s). New hook shot landed. Peak −4.46 dBFS, no clipping. First agy call timed out (15 min);
  a shorter brief worked.
- Low, CONFIRMED (frame 216.3 s; "18%" spoken 217.58 s): scene 10 18% bar shows with the 22% bar on "కమిషన్‌లో"
  (bars reveal in listed order) → 22% bar cue "₹37" (220.2 s). → v6.
- Owner (2026-12-01): readable brands in stock video/photos are fine — no longer a QA issue.

## v6 agy review (2026-12-01) — verdict pass

- Scene 10 bars 18% → 22% (3:40.3, after "₹37") → 25% (3:41.8, on "25%"). The 18% bar itself shows at the cut by
  design (engine "no empty opening" rule; its ₹37 label lands on "18%") — treated as intended.
- Caption drift 0.00–0.10 s at 0:14 / 2:40 / 4:48. No black frames, peak −4.32 dB, 0 clipped samples, all numbers
  match script.md. **v6 is the final cut.**

## v7 → v8 → v9 (2026-12-01): text animations (engine branch merged, 13e499f)

- v7 Claude frame check: beats shrank the scene 8/12 charts to ~55% and covered the scene 7 toon → engine
  `beats_overlay: true` (94dba5b) + scene 7 beats `bottom_right`. agy v7: every beat lands on its word, readable;
  lows: stamp glyph tight, scene 8 2nd tag brief, "60%/28% underline skips %" (WRONG — crop shows % underlined),
  scene 14 pill 0.3 s early (accepted).
- v8: charts full size, beats clear (agy confirmed). agy v8 new low: big_stat rule strikes the "్ల" descender of
  "కోట్లు" (CONFIRMED, present since v1) → rule gap + stamp padding (engine commit after 94dba5b); scene 8 GST tag
  cue "ప్రభుత్వం". Accepted low: ₹4.15 pill touches the bag corner (legible).
- v9 superseded by owner feedback before its agy pass (calc columns misaligned; owner: English labels, Telugu
  highlights only) → engine calc card one grid + subgrid (08645df); 61 labels switched to English.
- v10: QA text_overflow FAIL (scene 5 amounts 2 px past the edge, wider aligned card) → shorter labels. agy v10:
  columns aligned, English correct, rule/stamp fixed; flagged the end-card sub-line still Telugu — kept on purpose
  (end card = highlight; owner can override).
- v11: all gates PASS except duration; agy v11 **pass** (calc inside frame, caption drift ≤0.05 s, −14.0 LUFS).
  **Final = v11.**
- Owner 2026-12-01: end-card sub-line stays Telugu (end card incl. its CTA sub-line = highlight).
