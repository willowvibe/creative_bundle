---
name: deveekitchen-video-skill
description: All DeveeKitchen video rules live in skill deveekitchen-video; long videos run 3–5 min and open with ~10 s of real stock video under timed hook text beats
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4225b20d-20c6-4790-bd8f-e03843f5a707
  modified: 2026-11-30T12:21:55.800Z
---

From 2026-11-30, every DeveeKitchen video follows skill `deveekitchen-video`
(`video-projects/.claude/skills/deveekitchen-video/SKILL.md`, linked in `~/.claude/skills`). It gathers
the owner's rules: topic from the trend scan, numbers first, Sarvam second read, hook pass, AI policy,
voice, sidecar captions, thumbnail style, publish.yaml, the Studio checklist and slots.

New rule in it: **the first ≈10 s of a long video are real stock video** (moving shots, ~3 s cuts, no AI
stills), with the existing hook text overlay on top (white number, red pill question, yellow sub). Shorts
get the same in the first 2–3 s. **Long videos are 3–5 minutes** (owner, 2026-11-30; tiffin was 8:22).

**Why:** the owner asked for a stronger visual hook. The tiffin video opened on AI stills (accepted that one
time).
**How to apply:**
- Load the skill at the start of any DeveeKitchen work and copy its `checklist.md` into the video folder.
  Eight gates in order; nothing paid (voice, AI images) before the script gate and screen plan pass.
  Script gate: 10-s hook, full economics (every cost line, break-even, sensitivity), sourced facts,
  spoken Telugu. Clean visible watermarks off our own AI images only; keep the AI label and disclosure.
- Use `hook: {seconds: 10, beats: [{at, headline, sub}, ...]}` (video-editor, cap 12 s, max 4 beats), each beat
  on the word that says it.
- Thumbnails are an illustrated PoYo background with the subject on the left and Telugu text on the right.
  Make two; the owner picks. Tiffin: counter won.
- Gate 1 now includes a competitor check: if a Telugu video answered the same question in the last ~90 days,
  change the question (2026-11-30: Nihar Explains' biryani-point video → we chose the Swiggy order split).
- Before any paid step run the free engine checks: script load + `chart_check.py` in the skill folder
  (extruded bar_compare crashes on negatives at render time; the loader misses it).
- Owner sometimes pastes another AI's review: verify each claim, run wording through Sarvam, say what was applied.
- Related: [[deveekitchen-ai-image-policy]], [[deveekitchen-shorts-style]], [[shorts-hook-pass]],
  [[explainer-playbook-order]], [[sarvam-second-read-indian-languages]].
