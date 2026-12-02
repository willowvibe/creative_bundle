---
name: sticker-icons-all-explainers
description: IMPORTANT owner rule 2026-12-02 — every explainer (any channel, any lane) uses icon_style: sticker with motion (pop, keyline draw-in, idle loops, ₹ coin drop, cue pulse); an icon on every cost/actor; people drawn as people
metadata:
  type: feedback
---

**Rule (owner, 2026-12-02, marked important):** every `ve explain` explainer sets `icon_style: sticker` in its
front matter. This covers longs and Shorts with charts, DeveeKitchen and any other channel or topic. Every cost,
actor and quantity on screen gets an icon: calc and ledger rows, waterfall start/steps/end, bar_compare bars,
big_stat, sequence steps.

**What the owner saw:** on the tea stall long, the owner compared line icons, duotone badges and stickers, and picked
stickers ("a good thing across all types of explainer videos"). The full-colour drawings have a white keyline and a
drop shadow: a turbaned dairy farmer, a helper with a towel and steel tumbler, a tea plucker with a basket on her
back, a red LPG cylinder, a milk van. The money chain reads at a glance and the cards look made for the video, not
like a template. The motion is part of the look:
- a pop on the word;
- the keyline drawn in;
- idle loops: steam, flame, sway, bob;
- a ₹ coin that drops into the waterfall end icon with a coin sound;
- a red-ring pulse on a waterfall step's cue.

**Why:** plain line icons felt generic. Stickers make regular viewers see who gets the money (owner's chart rule:
plain charts, an icon next to every cost; see [[deveekitchen-spoken-telugu-conversation-hook]]).

**How to apply:**
- Use person stickers (`farmer`, `helper`, `plucker`) for people, never a leaf or a hand.
- If a sticker is missing, draw it in the same style (64×64, `sk-key` and `sk-art` groups in
  `video-editor/packages/core/src/video_editor_core/icons/sticker/`) before the script locks. Never mix a line icon
  into a sticker video.
- Stickers are about 1.5× line size, so check `text_overflow` on big_stat scenes.

Where it's written down:
- the top section of video-editor `docs/EXPLAINER_PLAYBOOK.md`;
- skills `video-editor` and `deveekitchen-video`;
- the engine, in 81fd111;
- the approved preview: `video-projects/videos/2026-12-01/tea-stall-anna/design/icon_styles.html`.
