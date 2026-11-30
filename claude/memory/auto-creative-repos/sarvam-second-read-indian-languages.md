---
name: sarvam-second-read-indian-languages
description: "Every Indian-language script (narration or dialogue) should get a Sarvam second read before the voice is bought — the owner's \"bridge\" for Indian-language lines"
metadata:
  node_type: memory
  type: feedback
  originSessionId: cbeb8302-ec2f-4327-a2a0-7c4e91e9bb2d
  modified: 2026-11-29T13:51:08.800Z
---

From now on, Telugu/Tamil/Hindi and other Indian-language narration or dialogue gets a blind Sarvam second read (flags unnatural, bookish, translated-sounding lines) before TTS is bought, then the owner reads it.

**Why:** On 2026-11-29 the owner noticed the Andhra map Short skipped it ("in future we need this as a bridge for indian language dialogues"); it was fine this time, but they want it standard.

**How to apply:** Drama episodes: `drama-studio/scripts/dialogue_check.py` (3 runs, keep ≥2 votes, `SARVAM_API`).
`ve explain` scripts: `video-editor/scripts/narration_check.py <script.md>` (built 2026-11-30, commit 4e771c0;
writes `<video>/review/narration_check.md`). First run (Swiggy biryani): 13 of 80 sentences flagged, 11 real —
mostly verbless fragments; skip rewrites identical to the original. Outside AI reviews the owner pastes also go
through it. Rewrites are hints; the owner's read is the gate. Related: [[explainer-playbook-order]], [[deveekitchen-shorts-style]].
