# Nuts & dry fruits laddu — beat outline (draft 1, 2026-12-04)

Long 16:9 only, ~4 min. Telugu ElevenLabs voiceover, kitchen sound kept under it, quiet music bed.
On-screen labels: ingredient names only (English), no amounts.
Raw footage: `/home/harish/Videos/nuts and dry fruits laddu/` (39 clips, 4K HEVC 30 fps; 07, 09, 24 stored portrait; 5 photos).

Clip numbers = recording order (see footage sheet). Times are target edit lengths.

| # | Beat | Time | Clips | Shows | Says (gist, Telugu written later) |
|---|---|---|---|---|---|
| 1 | Hook | 0:00–0:12 | 39, 38, photo 122145 | Laddus placed on the plate, close hero | "Sugar లేదు, jaggery మాత్రమే — ఒక్క laddu లో 10 nuts & seeds. ఇంట్లోనే ఎలా చేయాలో చూద్దాం." |
| 2 | All ingredients | 0:12–0:27 | 24, 18 (+16) | Big plate with every roasted ingredient | Quick list; labels pop in one by one |
| 3 | Almonds: soak & peel | 0:27–0:52 | 01, 02, 03, 04, 05, 17 | Hot water → almonds in → drain → peel → peeled almonds roasting | Why peel (skin off, softer bite) |
| 4 | Dry-roast one by one | 0:52–2:05 | 06–07 peanuts, 08–09 pumpkin seeds, 10–11 sunflower seeds, 12–13 chia seeds, 15 cashews, 19–20 poha, 21–22 makhana; 14/16 tipping into the plate between | Each 5–7 s, speeded up, name label | Low flame, roast each separately because each cooks at its own speed; makhana until crisp |
| 5 | Grind | 2:05–2:30 | 25, 26, 27, 28 | Into mixer jar → coarse powder | Coarse, not fine — keeps the crunch |
| 6 | Black sesame | 2:30–2:45 | 29, 30, 31 | Roast black sesame, add to the powder | — |
| 7 | Ghee + dry coconut | 2:45–3:05 | 32, 33, 34 | Ghee in pan → coconut → everything together | — |
| 8 | Jaggery | 3:05–3:25 | 35 | Jaggery melting in a little water | Melt fully, until it froths a little |
| 9 | Mix & shape | 3:25–3:55 | 36, 37 | Mixture into jaggery, stir, hand-mix, roll | Roll while warm |
| 10 | Close | 3:55–4:10 | 38, photos 112736/112739/121240/122139 | Laddus in bowl, photos | Storage + "try చేసి comment చేయండి" |

Skipped: 23 (empty stove).

## Ingredients (settled 2026-12-04)
Owner: 12–13 chia seeds, 29–31 black sesame. From zoomed frames: 10–11 sunflower seeds, 19–20 poha, 33 dry coconut roasted in ghee, 35 jaggery melted with water to a syrup.
Still open: storage (days, container) — left out of the narration until the owner says. Channel assumed DeveeKitchen.

## Edit and effects plan (owner asked 2026-12-04: transitions, zooms, effects as needed)

Source is 4K, master is 1080p, so every zoom is a crop from 4K: up to 2x punch-in with no quality loss.

- **Grade:** one warm, slightly contrasty grade on every clip so the 39 clips match (the steel plate shots run cooler than the black kadai shots).
- **Portrait clips 07, 09, 24:** crop to 16:9 from the 2160-wide upright frame (pan centred on the food), no blurred bars.
- **Speed:** long roasts and stirs run 2–6x (clips 35–37 are 35–82 s raw); slow back to 1x for the moments that matter (syrup bubbling, the mix going in, rolling a laddu). Short eased ramps, never a jump.
- **Zooms:**
  - Slow push-in (Ken Burns, ~5% over the shot) on every held shot longer than 4 s, so nothing sits static.
  - Punch-in (1.0 → 1.4–1.8x, eased, 0.4 s) on textures: peeling an almond, chia seeds, makhana, the coarse powder, syrup bubbles, a laddu pressed in the hand.
  - Hook: fast push into the laddus on the plate; close: slow pull-out from the bowl.
  - Ingredient plate (beat 2): the camera glides to each pile as its name pops.
  - Photos: Ken Burns pan and zoom.
- **Transitions:**
  - Inside a step: hard cuts on action (spatula moving, pour starting).
  - Between ingredients in beat 4: quick 0.3 s cross-dissolve, or a match cut, since most are the same kadai seen from the same angle.
  - Between steps: a short whip/slide (0.35 s) with a whoosh, plus a step pill ("Step 3 · Grind").
  - Hook → recipe: flash/whip; final shot → end card: dip to the brand colour.
- **Text:** ingredient-name sticker labels that pop in with a pop SFX (English, names only); step pills; Telugu title in the hook and on the end card (English labels / Telugu highlights rule).
- **Sped-up audio:** mute the raw track on any segment faster than 1.5x and lay 1x sizzle/stir from a calm stretch of the same clip under it (no chipmunk clatter).
- **Stabilise** any shaky handheld clip (vidstab) after the frame review.
- **Restraint (agy QA 1):** no Ken Burns on shots that already have hand/spatula motion; whoosh + step pill only at the big phase changes (Almonds → Roast → Grind → Jaggery & shape → Ready), plain dissolves elsewhere; beat 2 glides only if the piles sit in a clear arc, else labels over a slow push-in.
- **End card:** last 12 s keep the YouTube end-screen zones clear.
- **Sound:** kitchen sound kept under the voice (sizzle, stirring, the mixer whirr) and ducked when the voice speaks; whoosh on step transitions; pop on labels; soft music bed, ducked under the voice; master −14 LUFS.
- **Captions:** Telugu `.te.srt` sidecar (not burned).

## Build status (2026-12-04)

- v3 approved by the owner (watermark added), 3:51, −13.8 LUFS; thumbnail A ("Protein Bomb") picked; upload later
  (slot proposed Sun 13 Dec 18:00 IST, `publish.yaml`).
- `python3 build.py` rebuilds everything in ~4.6 min (GPU segments 197 s, assembly 31 s, mux 43 s); `--only <stage>`
  for parts. Delete `out/seg/NN.mp4` to redo one segment, then run `video` and `mux`.
- Spend: ElevenLabs 1,627 chars; PoYo nano-banana-2.1 thumbnail edits $0.04.
- QA: Sarvam read (`review/narration_check.md`), agy at script, render v1 and packaging (`review/agy_qa.md`).
