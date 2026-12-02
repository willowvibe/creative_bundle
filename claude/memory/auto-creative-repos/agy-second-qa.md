---
name: agy-second-qa
description: agy via Multi-CLI Ask-Antigravity QAs EVERY stage AND EVERY rendered version; basic issues fixed before moving on, improvements discussed with the owner. Stages: (research → script after Sarvam → calcs → frames → shots → voice → captions → packaging → final MP4)
metadata:
  type: feedback
---

Owner rule (2026-11-30): after Sarvam validates a script or dialogue, `agy` is the second reviewer, and it
reviews **every stage's check** of a video, not just the script and final cut. Call it through **Multi-CLI**
(`Ask-Antigravity` MCP tool); `agy -p` is only the fallback.

**Every version (owner, 2026-12-01):** each render version (v1, v2, …) and the final share copy gets its own agy
QA — never ship a version that only the previous one's review covered. **Basic issues** (wrong/early/late
elements, drift, clipped text, wrong numbers; readable brands in stock are fine — owner 2026-12-01) are fixed before moving on; **improvements** (engagement,
style) are listed for the owner to decide, then implemented if approved. The brief always asks for visual and
caption drift vs the voice (standard brief: playbook "Second QA at every stage").

**Brief size:** a long brief over a 5-min video timed out once (15 min); "keep it efficient: sample frames around
these timestamps" + a short do-not-flag list finishes in ~4 min. agy was wrong 3 of ~12 reviews (a "different
voice", "% not underlined", a 0.14 s "silence") — crop/measure before fixing. Judgement calls it raises (e.g. the
end-card sub-line language) go to the owner, not auto-fixed.

**Why:** the owner wants a second model's eyes on everything. It keeps finding what Sarvam and Claude miss:
5/5 real script problems on the Swiggy biryani script, a stray divider line in the scheduled tiffin cut, and
two late photo cards + a watermarked photo in the Andhra Short (video reviewed via Multi-CLI 2026-11-30).

**How to apply:** per-stage table, call details and rules live in
`video-editor/docs/EXPLAINER_PLAYBOOK.md` → "Second QA at every stage" (also skills `video-editor` and
`deveekitchen-video`). Essentials: `List-Antigravity-Models` + tiny test prompt once per session (on 401:
`systemctl --user restart multicli`); `gemini-4-hydrogen-high`; absolute `@/paths`; video on a scratch copy;
"read-only, already approved"; describe-first; JSON verdict; **verify every finding** (it misjudges too) and
save to `<video>/review/agy_<stage>.md`. Wording fixes go through Sarvam. Owner gates stay.
v4 Swiggy agy pass caught SRT/cue drift (+0.45 s by the end, MP3 header padding; engine fix f47b388) and an ANGKAS jersey.
Tea stall (2026-12-02): a 4-min video in one call timed out at 900 s; two halves with a short brief and a do-not-report list finish. agy was right on every v1 render finding (calc rows early, waterfall drift, music cut, a black frame); check drift with an STT that gives word timestamps (Scribe), not the json.
Open item: Andhra Short fixes (late cards 10/3, kaja photo, SRT cues 1/12) — owner said "not now" 2026-11-30.
Related: [[sarvam-second-read-indian-languages]], [[deveekitchen-video-skill]].
