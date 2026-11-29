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

**How to apply:** For drama episodes use `drama-studio/scripts/dialogue_check.py` (3 runs, keep ≥2 votes, `SARVAM_API`). For `ve explain` scripts an adapter that sends each scene's `narration` is still needed — offer to build it (delegate to cheapag) the next time an Indian-language explainer reaches stage 2, then run it. Rewrites are hints; the owner's read is the gate. Documented in `video-editor/docs/EXPLAINER_PLAYBOOK.md` stage 2 and the video-editor skill. Related: [[explainer-playbook-order]], [[deveekitchen-shorts-style]].
