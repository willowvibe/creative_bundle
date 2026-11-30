---
name: isometric-charts-stage1
description: "Isometric \"board\" chart look — stage 1 shipped in ve (waffle, extruded/stacked bars, iso waterfall); stage 2 (cross-scene board + camera) not started"
metadata:
  node_type: memory
  type: project
  originSessionId: c5ed35fc-a2e6-4a76-87d7-540a54e4cdab
  modified: 2026-11-29T19:03:32.860Z
---

On 2026-11-30 the isometric 2.5D look (reference Short g3DwvpaRajA, Coal India IPO) was trialled in
`tool-lab/trials/2026-11-30-isometric-explainer/` with a go verdict, staged. Stage 1 shipped as
video-editor `4a80031`: `layout: waffle`, `bar_compare` `style: extruded|stacked`, and `waterfall`
`style: isometric`. It is CSS-only and goes in the left half beside a calc card. The tiffin teardown
(video-projects `45511f7`) was the first user. It was re-rendered at 8:22 with captions off (sidecar)
and passed QA 27/27. The owner approved it on 2026-11-30 ("tiffin video was good"); scheduled 6 Dec 18:00 IST (URoi5s_zDH4).

**Why:** the owner picked "Stage 1 first". Stage 2 (persistent `board:` with camera pans across consecutive
scenes, ~4–5 days, needs a chunk-boundary test) waits until stage 1 videos prove the look.

**How to apply:**
- Before starting stage 2, ask how the tiffin cut and any Shorts using these layouts did.
- Known weak spots: about 40–45% of the 16:9 width, a cramped 7-column waterfall, and the waffle cue
  pulled to 0.4 s.
- The 720p share copy and the creative_bundle sync were not refreshed for this change.
- Related: [[explainer-playbook-order]], [[repos-share-bundle]], [[cheapag-fallback-claude-subagent]].
