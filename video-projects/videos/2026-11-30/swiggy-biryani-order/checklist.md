# DeveeKitchen video checklist — swiggy-biryani-order

Copy into `videos/<date>/swiggy-biryani-order/checklist.md`. Tick `[x]`, or write `n/a — <reason>`.
Rules behind each line: skill `deveekitchen-video` (section in brackets). Nothing paid before gate 4 passes.

## 1 Topic [§1]
- [x] Trend-scan evidence (outlier ratio, Telugu demand) noted in `notes.md`
- [x] Slot in the channel kit pipeline table (#7, next long after tiffin)
- [x] Owner picked it (2026-11-30: angle A, Swiggy order split)

## 2 Facts and economics [§1, §2a]
- [x] Revenue: units × price, both sourced (per order; 250 plates/day estimate)
- [x] Every cost line (ingredients, fuel, rent, wages, power/water, packaging, wastage, owner's time; licences n/a — < ₹1/plate, see tiffin R8)
- [x] Per unit → day → month, break-even (131 plates/day)
- [x] One sensitivity (commission 18/22/25%; ₹40 coupon)
- [x] One comparison for scale (same plate dine-in ₹90 vs app ₹24)
- [x] Model in code with passing tests; estimates marked అంచనా
- [x] Every number and fact sourced and dated in `research.md` (weak: commission, delivery fee, rider pay, dine-in price, fixed costs — all labelled estimates)

## 3 Script [§2, §2b]
- [x] Hook: number/stake + question in the first 10 s, no intro; spoken line = overlay beats = first shot
- n/a — long video
- [x] Arc: question → picture → money step by step → surprise → answer → what decides it → comment question
- [x] Open loop teased early and paid off (₹40 coupon: scene 2 → scene 11)
- [x] ≥ 1 new fact per minute, each sourced
- [x] Spoken Telugu, sentences ≤ 15 words, numbers via `pronunciations:`, no filler (Sarvam read pending)
- [x] Length: long 3–5 min (≈ 265–440 words at ~88 words/min) / Short 45–60 s — 410 words ≈ 4.6 min
- [x] Every spoken number has an on-screen card on that word
- [x] Close: one-line answer + comment question + next video

## 4 Screen plan [§3, §4]
- [x] First ≈10 s: 3–4 real stock video shots + `hook.beats`
- [x] Every present-day shot is licensed stock video / archive / Commons, pinned as `file:`, no watermark
- [x] Shots fit the setting (South Indian, steel plates, no cutlery, no foreign signage); no repeats
- [x] Contact sheet (shot vs narration line) saved
- n/a — no AI shots (s7_1 is a hand-drawn toon). AI shots: illustrated, past scenes only, prompts written, one locked style; no deities/idols/temple interiors

## 5 Owner read [§2]
- [x] Sarvam second read run, hints applied or rejected (13 flagged, 11 applied; `review/narration_check.md`)
- [x] Owner approved the script (2026-11-30, "Yes, start the shot plan")

## 6 Build [§4, §5]
- [x] Voice bought (ElevenLabs, owner's voice); `character_count` before/after recorded
- n/a — no AI images. AI images generated, **visible watermarks removed** (crop/inpaint), checked at 100%, labelled AI చిత్రం
- [x] Music bed + UI sounds; captions sidecar (no burned captions)
- [x] Render passes QA (all but duration; owner kept 5:17, 2026-11-30)

## 7 Review [EXPLAINER_PLAYBOOK §12]
- [x] Frame review checklist done
- [ ] Owner watched the cut end to end with sound; `research.md` signed

## 8 Package and ship [§6–§9]
- [ ] Two thumbnails, owner picked one
- [ ] `publish.yaml` validated (`social validate`), pinned comment ready
- [ ] Studio checklist done, scheduled in the right slot
- [ ] `publish-log.json`, pipeline table, change log updated; committed
- [ ] After public: sources comment pinned
