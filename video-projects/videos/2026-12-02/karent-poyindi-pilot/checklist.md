# DeveeKitchen video checklist — karent-poyindi-pilot

Copy into `videos/<date>/<slug>/checklist.md`. Tick `[x]`, or write `n/a — <reason>`.
Rules behind each line: skill `deveekitchen-video` (section in brackets). Nothing paid before gate 4 passes.

## 1 Topic [§1]
- [x] Trend-scan evidence (outlier ratio, Telugu demand) noted in `notes.md` (yt-dlp search 2026-12-02; full `yt_trend_scan.py` not run)
- [x] Same question not already answered by a Telugu video in the last ~90 days (competitors checked; avakaya rejected)
- [x] Slot in the channel kit pipeline table (row 10, pilot, not scheduled)
- [x] Owner picked it (2026-12-02: "Yes, go ahead" on కరెంట్ పోయింది)

## 2 Facts and economics [§1, §2a]
- n/a — story pilot, no economics: Revenue: units × price, both sourced
- n/a — story pilot, no economics: Every cost line (ingredients, fuel, rent, wages, power/water, licences, packaging, wastage, owner's time)
- n/a — story pilot, no economics: Per unit → day → month, break-even
- n/a — story pilot, no economics: One sensitivity (what moves the answer most)
- n/a — story pilot, no economics: One comparison for scale
- n/a — story pilot, no economics: Model in code with passing tests; estimates marked అంచనా
- [x] Every number and fact sourced and dated in `research.md` (period details; no numbers on screen)

## 3 Script [§2, §2b]
- [x] (story) Hook: blackout at 2.5 s + Chinna's shout at 0:06 — Hook: number/stake + question in the first 10 s, no intro; spoken line = overlay beats = first shot
- n/a — not a Short: (Short) hook pass: 6–8 hooks scored, top 2 to the owner
- n/a — story arc instead (cut → lantern → cooking → roof → plate → fight → lights back → close): Arc: question → picture → money step by step → surprise → answer → what decides it → comment question
- n/a — story pilot: Open loop teased early and paid off
- n/a — story; period facts in research.md: ≥ 1 new fact per minute, each sourced
- [x] Spoken Telugu (Sarvam + 2 agy passes; owner read pending), sentences ≤ 15 words, numbers via `pronunciations:`, no filler
- n/a — 2:00 pilot (owner question open in notes.md): Length: long 3–5 min (≈ 265–440 words at ~88 words/min) / Short 45–60 s
- n/a — no numbers spoken: Every spoken number has an on-screen card on that word
- [x] Every sentence has its verb (no spoken fragments)
- n/a — no ve explain script/charts: Free engine checks pass: script loads (calc + tally), every chart scene test-renders
- [x] (story) Close: narrator line + comment question; next episode (Sankranti) to be named in the end card — Close: one-line answer + comment question + next video

## 4 Screen plan [§3, §4]
- n/a — fully illustrated 1990s story (Rev 4 allows illustrated past scenes): First ≈10 s: 3–4 real stock video shots + `hook.beats`
- n/a — no present-day shots: Every present-day shot is licensed stock video / archive / Commons, pinned as `file:`, no watermark
- [x] Shots fit the setting (steel plates, eating by hand, 1990s props; avoid list in research.md) — Shots fit the setting (South Indian, steel plates, no cutlery, no foreign signage); no repeats
- [x] Contact sheet (shot vs narration line) saved: `stills/contact_sheet_picks.jpg`, 16 picks + sheets, 0 Flow credits, agy `review/agy_stills.md` (4 retakes); animatic v2 `animatic/animatic_v2.mp4`, agy `review/agy_animatic.md`
- [x] AI shots: illustrated, past scenes only, prompts written (`shots.json`), one locked style; no deities/idols/temple interiors

## 5 Owner read [§2]
- [x] Sarvam second read run, hints applied or rejected (`review/dialogue_check.md`, decisions in script.md)
- [x] Owner approved the script (2026-12-03, read aloud, v3 as written incl. "మహా ఉక్కపోత")

## 6 Build [§4, §5]
- [x] Voices bought (ElevenLabs: Janaki, Jayesh M, Sindhuja/Deepti pitched for the kids, owner's clone for the close); ~674 chars, counter 9,983 before
- [x] AI images generated, Flow sparkle/AI badge cropped (10%), corners checked at 100%, AI చిత్రం label to the end
- [x] Music bed (PoYo, 20 cr) + ElevenLabs SFX; Telugu `.te.srt` sidecar, no burned captions
- [x] Render v3 passes QA (agy v2 fix → v3 pass, `review/agy_render.md`); −14.4 LUFS

## 7 Review [EXPLAINER_PLAYBOOK §12]
- [ ] Frame review checklist done
- [x] Owner watched the cut end to end with sound and passed it (2026-12-03); `research.md` signed

## 8 Package and ship [§6–§9]
- [ ] Two thumbnails, owner picked one
- [ ] `publish.yaml` validated (`social validate`), pinned comment ready
- [ ] Studio checklist done, scheduled in the right slot
- [ ] `publish-log.json`, pipeline table, change log updated; committed
- [ ] After public: sources comment pinned
