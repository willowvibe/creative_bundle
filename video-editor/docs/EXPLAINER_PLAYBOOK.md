# Explainer playbook: the order we build a `ve explain` video

The process for numbers-led explainers (business breakdowns, cost teardowns, "how much does X really
make"). It comes from the DeveeKitchen tiffin-centre teardown (2026-11-25 → 26: nine renders, one
outside review) and the chai-stall pilot before it. Feature syntax lives in `STOCK_EXPLAINERS.md`,
render speed in `RENDERING.md`; this file is the **order** and the **rules learned the hard way**.

Each stage ends with a check. Do not start the next stage until the check passes: every stage after
the voice is locked is cheap to redo, every stage before it is not.

| # | Stage | Ends with |
|---|---|---|
| 1 | Research and the number model | a model file whose output the script quotes |
| 2 | Story and script | owner-approved narration, digits + pronunciations |
| 3 | On-screen calculations | every `calc`/`tally`/`ledger` row checked against the model |
| 4 | Geography | map scenes with bbox, regions and spoken cues |
| 5 | Screen plan (layout per scene) | one visual per scene, text and chart rules applied |
| 6 | Timing and animation | every element appears on a spoken cue |
| 7 | Stock and stills | approved shots pinned as `file:` |
| 8 | Voice (paid, locks the timing) | per-scene narration cached |
| 9 | Music, SFX | bed chosen, UI sounds on |
| 10 | Captions | digits, no orphan tokens |
| 11 | Hook, end screen, packaging | hook in 3 s, end card clear for end screens |
| 12 | Render, frame review, outside review | QA passes, review fixes applied |

**Changes from the first draft of this order** (owner's list: script → calculations → geography →
text/graphs → animations → stills/stock → audio → captions → rest):

- **Numbers before the script.** The tiffin spec's claim ("the owner keeps almost nothing") did not
  survive the arithmetic (≈ ₹3,760/day, break-even 152 plates). Build the model first, then write
  the story the numbers tell. The calc cards (stage 3) are then a check of the script against the
  model, not new maths.
- **Voice before visuals are final.** Every on-screen cue, caption and chunk boundary is timed from
  the narration's word times. Lock and buy the voice (stage 8) once the script and screen plan are
  final; after that, a text edit re-buys that scene's narration and shifts every later cue.
- **Hook and end screen are planned with the script, not left to "remaining".** They need narration
  and screen space; adding a hook scene later renumbers every scene id and re-buys all narration.
- **Music and SFX stay late**: they never change timing.

## IMPORTANT: sticker icons + motion on every explainer (owner rule, 2026-12-02)

Set **`icon_style: sticker`** in the front matter of every explainer, on any channel or topic, not only
DeveeKitchen. Give an icon to every cost, actor and quantity on screen: calc and ledger rows, waterfall
start/steps/end, `bar_compare` bars, `big_stat`, sequence steps.

**What we saw.** The owner compared three styles on the tea stall long: plain line icons, duotone badges and stickers.
Stickers won clearly. With full-colour drawings, a white keyline and a drop shadow, the chain of people reads at a glance:
a turbaned dairy farmer, a helper with a towel and steel tumbler, a tea plucker with a basket on her back, a red LPG
cylinder, a milk van, a stall with an awning. The cards look made for the video, not like a template.

The motion is part of the rule and comes on automatically with stickers:
- a **pop** entrance on the row's or step's word;
- a white keyline **drawn in** before the colour fills;
- small idle loops: steam on the chai, a flickering gas flame, swaying leaves and cane, a bobbing van;
- a **₹ coin drop** with a coin sound into the waterfall `end` icon (or a calc row with `coin: true`);
- a red-ring **pulse** when a waterfall step's `cue` is spoken.

Rules that go with it:
- **People are drawn as people.** Use `farmer`, `helper` and `plucker`, never a leaf or a hand for a person.
- **When a cost or actor has no sticker, draw one** in the same style before the script locks: 64×64, a
  `sk-key` keyline group and an `sk-art` colour group in `icons/sticker/`, with a line-style alias.
  Don't fall back to a line icon inside a sticker video.
- **Keep a scene light.** At about 1.5× line size a sticker can push a big_stat over the frame: the tea stall
  scene 2 headline plus icon plus tags overflowed by 39 px. Check `text_overflow` and drop an icon there first.
- **Sources:** names and design are in `STOCK_EXPLAINERS.md` → "Checked calculations" / icons. The approved
  look is `video-projects/videos/2026-12-01/tea-stall-anna/design/icon_styles.html` (row C); the engine change is
  81fd111.

## Second QA at every stage: agy through Multi-CLI (owner rule, 2026-11-30)

Every stage's check gets a second reviewer: Antigravity (`agy`, Gemini) called through the **Multi-CLI**
MCP server (`Ask-Antigravity`). It reads files, looks at images and watches video with sound. Sarvam
still does the line-by-line Indian-language read first (stage 2); agy reviews the whole thing after it.
The first runs earned their keep: 5/5 real script problems on the Swiggy biryani script, a stray divider
line in the scheduled tiffin cut, and two late photo cards in the Andhra Short (2026-11-30).

**How to call it**

1. Once per session: `List-Antigravity-Models`, then a tiny read-only prompt to `Ask-Antigravity`; it
   must answer. On failure: `claude mcp list | grep Multi-CLI`; on 401, `systemctl --user restart
   multicli` (needed after any `multicli service install/refresh`, which rotates the token; never run
   `multicli service install --help`, it reinstalls).
2. `Ask-Antigravity` with `model: gemini-4-hydrogen-high`, `sandbox: false`, `changeMode: false`.
   Reference files by **absolute** `@/path` (it does not run in your cwd). For video, copy the file to a
   scratch folder first. Say in the brief: read-only, already approved, do the review now, edit nothing.
3. Ask it to **describe what it sees first** (a few timestamps or frames), then list real problems only,
   as JSON: `{"verdict":"pass"|"fix","items":[{"where","what_i_see","problem","severity"}]}`
   (schemas: `agy_script_schema.json`, `agy_visual_schema.json` in the `deveekitchen-video` skill).
4. A call takes ~1–5 min (script ≈ 2.5 min, 50-s video ≈ 4 min); run it while you do other work.
5. Fallback only if Multi-CLI fails: `agy -p "<brief>" --model gemini-4-hydrogen-high --sandbox --mode
   plan --output-format json --json-schema <schema> --print-timeout 480s` (use `--mode auto` on a
   scratch copy for video: plan mode waits for approval and times out).

**What to send at each stage**

| # | Send | Ask it to check |
|---|---|---|
| 1 | research notes + model file and its output | sources per claim, arithmetic, numbers that contradict each other |
| 2 | `script.md` after the Sarvam read | spoken vs on-screen amounts, grammar/case, idiom, claims the model does not back |
| 3 | script + `tally.py` output | every `calc` row and tally move against the model, rounding |
| 4–6 | test renders / frames of map, layout and animation scenes | wrong district, collisions, text cut off or under the Shorts UI, elements before their cue |
| 7 | contact sheet of pinned shots and stills | shot fits the line, repeats, watermarks, AI look, wrong food/place |
| 8–9 | per-scene narration (+ mix if ready) | mispronounced words and numbers, music over voice, loud SFX |
| 10 | caption file / burned frames + the audio | cue timing vs voice, line breaks, orphan tokens, Telugu spelling |
| 11 | hook frames, end card, title/thumbnail options | hook by 1 s, end-screen zone clear, title matches the video |
| 12 | the share MP4 (scratch copy) | the frame-review checklist below, with timestamps |

**Every version, not just every stage (owner, 2026-12-01).** Each rendered version (v1, v2, …) gets its own agy
pass on its share copy; a version is never shipped on the strength of the previous version's review. **Basic
issues** — an element early/late against its word, caption or audio drift, clipped or overlapping text, a wrong or
non-adding number, a black/frozen frame — are fixed and re-rendered before moving on.
**Improvements** (engagement, style, pacing) are listed for the owner, who decides; implement only what is approved.

**Standard render brief** (paste, then add the version's known/accepted items so agy doesn't repeat them):

> Read-only QA of `<share mp4>` (+ `<script.md>`, `<.te.srt>`, `<previous review>`). Already approved, no plan,
> edit nothing. First describe what you see and hear at 4–6 timestamps. Then: (a) did each fix from the previous
> review land (timestamp)? (b) real problems only, every scene: **visual drift** — any chart item, card, tally,
> overlay or shot that appears before or long after its spoken word; **caption drift** — SRT cues vs the voice,
> cumulative lateness, cues in silence; wrong number spoken vs shown, numbers that don't add up; clipped,
> cut-off or overlapping text; watermarks (readable brands in stock are fine — don't flag); Telugu errors on screen or in the SRT; audio level
> jumps, clicks, doubled SFX; black/frozen frames; abrupt start/end; claims research.md doesn't back.
> JSON: `{"verdict","items":[{"where","what_i_see","problem","severity"}]}`.

**Brands:** a readable brand or logo in licensed stock video/photos is acceptable (owner, 2026-12-01); still reject
watermarks/preview overlays, wrong setting and wrong food.

Measure agy's timing claims before fixing (silencedetect / word times / a frame at the cue): on the Swiggy video it
was right about the SRT drift and the Swiggy step, wrong that a scene 8 sentence was "a different voice".

**Rules**

- **Verify every finding** on frames, audio (`silencedetect`, word times) or the file before fixing; agy
  misjudges too (a mid-video slide called the end screen; a "silence" that was 0.14 s).
- Save the checked list to `<video>/review/agy_<stage>.md` with a CONFIRMED / wrong / not checked column.
- Wording changes it suggests go through Sarvam before they reach the script.
- It does not replace the owner gates (script approval, final cut watched with sound).

---

## 1. Research and the number model

- **Run the competitor check before the model.** If a video in the same language already answers the
  question, the angle changes. Tea stall, 2026-12-02: "how much does the owner keep / break-even cup / per hour" was
  already a 272K-view Telugu video. We switched to "where does ₹15 go", a per-cup split down the chain to the dairy
  farmer and the tea plucker, before any model was built.

- Put every input in `research.md` with a source, a date and whether it is a **fact** (dated public
  price) or an **estimate** (labelled so on screen). Owner signs off (`verified_by`, `verified_on`).
- Write the model as code in the video folder (`tally.py` with `--table`, `--cities`; `test_tally.py`).
  The script quotes its output; nothing on screen is computed by hand.
- **One base for every rate.** Compare like with like: the review caught the owner's hourly rate on
  30 days × 12 h next to the master's on 25 days × 12 h. Pick the base once in the model.
- Round the way the screen will show it, and let derived figures say "సుమారు / about".

**Check:** `python3 tally.py --table` matches every number you plan to say.

## 2. Story and script (`script.md`)

- **Shape:** cold open with the question (≤ 20 s) → build the total up → take costs off one by one
  → the day's ledger → where the money goes → sensitivity (break-even, slow day, price vs cost) →
  comparison (cities) → the three numbers that decide it → viewer question.
- **Numbers as digits in the narration** (`₹4,218`, `20%`), with the spoken words in
  `pronunciations:`. Captions and calc cues then show and match digits. The voice reads the same
  words, so existing narration is reused.
- **English terms where viewers use them:** `Sales`, `LPG`, `Rent`, `Break-even`, `FSSAI` on labels
  (`అమ్మకం · Sales`).
- **Cut asides before the voice is bought.** Each aside you remove now saves a re-take later. The
  tiffin cut lost a minute of: methodology notes in the first 40 s, a source's side price, how
  batter is made, a point made twice (gas → menu price), a city's cost breakdown before the reveal.
- **Watch idiom.** Literal translations read oddly (`పెద్ద మీట` for "lever" → `అసలు కీలకం`).
- **Never insert a scene after the voice is bought.** Scene ids are positional; a new scene re-buys
  every later scene's narration and re-runs every footage search. Overlay instead (`hook:`).
- `target_seconds` close to the real length (QA allows ±10%).

- **Indian-language second read (Sarvam), before the voice is bought.** For Telugu, Tamil, Hindi and
  other Indian-language narration or dialogue, run a blind Sarvam read of every spoken line as a bridge
  between the draft and the owner's read: it flags lines that sound bookish, clipped or translated.
  For an explainer: `uv run python scripts/narration_check.py <video>/script.md` (sarvam-105b, every
  narration sentence, 3 runs, keep flags in ≥ 2; needs `SARVAM_API`; writes `<video>/review/narration_check.md`).
  Drama dialogue: `../drama-studio/scripts/dialogue_check.py`. First real run (Swiggy biryani, 2026-11-30):
  80 sentences, 13 flagged, 11 worth fixing — mostly fragments with no verb that read fine but sound abrupt
  spoken; 2 rewrites were identical to the original. Rewrites are hints; log what you applied under the
  report; the owner's read stays the gate. Outside reviews (another AI, a friend) get the same read.
- **Length from word count:** Telugu narration runs ≈ 88 words a minute (tiffin: 737 words = 8:22), so a
  3–5 min video is ≈ 265–440 words.

**Check:** Sarvam second read, then the agy review (Multi-CLI, see "Second QA at every stage"), then the
owner reads the Telugu script; every spoken number appears in `tally.py` output.

## 3. On-screen calculations

- `calc` rows: `expr` is evaluated and must equal `amount`; `in_tally: false` for helper rows; the
  scene's `tally` must move by exactly the in-tally rows. Quote any `expr` **or `label`** with a comma (an
  unquoted "Delivery fee (incl. GST, est.)" split the YAML entry).
- **Labels in English** (owner, 2026-12-01): calc rows, chart labels, tally, progress, sequence steps, sub-lines
  and small tags are English; Telugu only for the hook, big_stat headlines, punchline pills/stamps and the end
  card (its CTA sub-line too). Keep every `cue:` on the spoken Telugu word.
- The calc card is one grid (08645df): label / expression / "=" / amount columns line up across rows, so the
  card is as wide as its widest label plus widest expression. Keep labels short (the number goes in the
  expression: "GST on commission", not "GST on commission 18%"); `text_overflow` fails a card past the edge.
- **Order on screen is fixed by the renderer:** expression when its first number is spoken → result
  when the amount is spoken → tally counts 1.0 s later → the ± pill when the count ends. Write the
  narration so the expression's numbers are said before the result (within 6 s).
- Two rows with the same amount are fine: each is matched where it is said, in order.
- **Paise and rounded numbers (83ef04f):**
  - A row's amount is found in the narration even with trailing zeros ("₹4.20" matches 4.2).
  - Paise said as a whole number match too ("75 పైసలు" matches 0.75).
  - When the narration rounds a number the card shows exactly (says "₹67,000", the card shows ₹66,840), give the
    row `cue: "67,000"`. Without a cue the row falls back to a stagger and lands seconds early. Before 83ef04f
    every paise row in the tea stall did this, 5–18 s early.
  - The last row of a scene can't land later than 1.6 s before the scene ends, so a number in the scene's final
    words shows about 1 s early. Move it earlier in the sentence if it matters.
- **Keep expressions short.** `₹280 ÷ 25 kg × 4.3 × 2.5 g ÷ 1000` pushed the card 219 px off screen. Write
  `₹280/రోజు ÷ 25 kg ఆకు` (a `/` or a word makes the evaluator skip it) and put the extra step in a beat.
- **No `%` in `expr`:** the evaluator reads numbers and `× ÷ + −` only, so `₹289 × 5%` evaluates to 1,445.
  Write `₹289 × 0.05` and put the percent in the label.
- **The tally is one cash box for the whole video,** whatever its label: a scene's in-tally rows must add
  up to the move from the previous scene's value. When the story changes whose money it follows (your bill
  → the hotel's share), show the deductions as rows rather than jumping the chip.
- **Prices as a menu shows them:** round a modelled price to the whole rupee in `tally.py` (₹288.60 → ₹289)
  so per-row rounding on screen adds up; otherwise the cards miss by a rupee.
- Drop the tally chip once the story leaves the single centre (city comparison), so it never
  contradicts other numbers on screen.

**Check:** `ve explain` preflight passes the arithmetic checks (or, for free, `load_explainer_script`);
read each calc card aloud with its narration line.
- **Render the charts before buying the voice.** The script loader does not catch render-time errors: an
  `extruded`/`isometric` `bar_compare` rejects values below zero (use a `waterfall` that ends below zero).
  Call `render_typographic` on every `typographic` scene once (`chart_check.py` in skill `deveekitchen-video`).

## 4. Geography

- Only when place matters (cities compared, a route). `layout: map` with `state:` regions, `markers`,
  `bubbles` placed `at:` a place or by `lon/lat`, and a `bbox` around the area that matters.
- The map fits the `bbox` with a 4% margin, centred. Anything outside it is not shown, so include a
  river or neighbour in the bbox if the story needs it.
- Each bubble gets a spoken `cue` so cities appear as they are named (a 38 s map with everything at
  once is a still frame). Colliding labels and bubbles are nudged with leader lines automatically;
  still check the frame.
- A whole video made of map scenes (a 9:16 "famous X of every district" Short) has its own recipe:
  `MAP_SHORTS.md` (photo cards, zooms on cues, sidecar captions, photo paths and crops, same-job re-renders).

**Check:** QA `map_markers` and `map_motion` pass; frame shows the region filling the plate.

## 5. Screen plan (layout per scene)

- Alternate **footage** scenes (stock or stills under the tally and calc card) with **chart** scenes
  (`donut`, `waterfall`, `line`, `bar_compare`, `ledger`, `big_stat`, `sequence`, `waffle`, `map`). Never two
  near-identical charts back to back.
- **Isometric charts** (the "board" look; `docs/templates.md`, trial
  `../tool-lab/trials/2026-11-30-isometric-explainer/`):
  - `layout: waffle` for a share of 100 ("₹31 of every ₹100 stays");
  - `bar_compare` with `style: extruded` for a stark A-vs-B, or `style: stacked` with `slab:` when the bar
    *is* a count of units (30 day-slabs of ₹3,764 = the month);
  - `waterfall` with `style: isometric` (all levels ≥ 0).

  They are about square, so on 16:9 they fill only about 40–45% of the width. With a calc card they move
  to the left half. A 7-column waterfall gets cramped; keep isometric waterfalls to about 5 steps. Persistent
  boards with camera pans across scenes (stage 2) are not built yet.
- **Charts must match the story's numbers:** the line chart's x-axis ends at our case (300 plates,
  not 330); bars are linear (₹40 vs ₹300 must look 7.5×); the donut centre counts up slice by slice;
  the waterfall builds left to right.
- **No blank openings:** every chart scene shows something by 0.6 s (the renderer enforces 0.4 s).
- Text on screen is short: a label, a number, a unit template (`₹{v}/రోజు`, `₹{v} L`). No sentences.
- **Text animations (`beats:`, docs `STOCK_EXPLAINERS.md` → Cue-tied text beats)** on static stretches and
  punchlines. What worked on the Swiggy pilot (agy's ranking): a `counter` for a striking change
  ("₹2 → ₹17.58"), sequence `focus: true` + `highlight:` for the key numbers, a pill for the payoff number
  ("≈ ₹12 మాత్రమే"), tags revealing a big_stat's facts one by one. A `stamp` is strongest used once.
  - On a chart scene, beats shrink the chart to make room; when the beats sit in an empty corner set
    `beats_overlay: true` (94dba5b) and check a frame — a bottom tag had shrunk a waterfall to ~55%.
  - Over an illustration, use `place: bottom_right`/`bottom_left` on empty space; `under_calc` landed on the art.
  - Move facts from a big_stat `sub` into tags rather than showing both.
- `progress:` (the chapter checklist, top-left under the tally) covers the left of a full-width
  waterfall. It hid the ₹15 and ₹3.15 bars in the tea stall long, so it was dropped. Use it only when no chart
  scene fills the top-left corner, and check a frame.
- **A big_stat headline must fit on one line.** "400 కప్పులు" wrapped and pushed "400" off the top. Put
  the unit in `sub:` (`headline: "400"`, `sub: కప్పులు రోజుకి …`).

**Check:** one sentence per scene saying what is on screen and why.

## 6. Timing and animation

- **Every element appears on a spoken cue.** `cue: false` means "visible from the first frame";
  that is what put "మిగతావి" and "మిగులు" on the waterfall before the bars, and "మన సెంటర్" on the
  break-even line before break-even was explained. Give each its word (`cue: కాదు`, `cue: నష్టం`).
- A cue word must be in that scene's narration (QA `cues` fails otherwise).
- **Review pause frames, not just playback.** Reviewers scrub. Anything mid-tween must still read
  correctly: the tally's ± pill now waits for the count to end for this reason.
- Photos get a visible Ken Burns (1.00 → 1.10, alternating pan); clips keep their own motion.
- **Word times can drift a whole phrase (fixed in 83ef04f).**
  - Per-scene timing pins phrase ends to pauses. A comma with no pause ("అద్దె,") once took the
    sentence-end pause, and every later word slid 2–6 s. The last four waterfall steps were 2–4 s late.
  - The matcher is now order-preserving and leaves a comma unpinned when no pause is near.
  - The fix depends on `pronunciations:` listing **every** spoken number, because the proportional estimate counts
    spoken characters.
  - When agy or a frame says something drifts, check it with an STT that gives word timestamps (ElevenLabs
    Scribe, a few cents). Don't trust the json.
- Labels that sit close (a mark label and a dot label at the same height) collide; keep labels short
  ("Break-even" with the 152 under it, not "Break-even · 152").

## 7. Stock and stills

- Write every shot for **the setting**: Hyderabad / South India, steel plates, banana leaf, no
  cutlery, no foreign signage. The review flagged stock that passed the vision judge but broke the
  setting: vada with fork and knife, a Gujarati puja shop, a North Indian market arch, western
  meal-prep boxes, bakery bags, a resort ceiling, a Hindi sugarcane cart, a checkered bistro.
- **Hook pacing:** in the first 20 s cut about every 3 s (five shots in scene 1).
- **DeveeKitchen visual hook (owner, 2026-11-30):** the first ≈10 s are real **stock video** (moving
  `.mp4` shots, not stills, no AI), 3–4 shots, with the hook text overlay on top (stage 11). Charts start
  after it. Shorts squeeze the same idea into the first 2–3 s. Full rules: skill `deveekitchen-video`.
- **Free stills: Google Flow through Claude in Chrome** (Image, Nano Banana, 0 credits, 16:9, two
  variants). Procedure and gotchas:
  - one prompt at a time; a second prompt typed while one is running is dropped;
  - prompts end `documentary photo, 16:9, no readable text, no logos` (+ `no cutlery` for food);
  - downloads: Chrome blocks a site's second automatic download until the owner allows "download
    multiple files" for flow.google.com; ask once, then download every tile as a file;
  - pick the better variant at full size (look for garbled text, extra fingers, repeated props);
  - save as `footage/<scene>_<what>.webp`, `file:` with `ai: true` (the AI label covers Flow's
    sparkle), and log prompts in `flow/prompts.md`.
- PoYo AI stills (`ve`'s image chain) are the paid fallback (≈ $0.13 a still).
- **AI food and people: illustrated historical scenes only (DeveeKitchen, owner 2026-11-29).** The present
  is real (archive, own footage, stock, Commons); a past scene (1400s kitchen, 1800s farm workers eating)
  may be AI, but in one locked illustrated style, never photoreal: end prompts with
  `illustrated, painterly, soft textured brush style, not photorealistic, no readable text, 16:9` (or 9:16)
  instead of `documentary photo`. No AI deities, idols or temple interiors. Label `ai: true` and turn on
  YouTube's altered/synthetic disclosure.
- **Shot contact sheet:** 3 frames per clip (15/50/85%), so you can see what the whole clip shows, not one thumbnail.
  The tea stall review caught:
  - readable shop phone numbers on a wall;
  - a Turkish tea pour;
  - a papaya seller under a "who gets the money" line;
  - an empty stall under "full busy";
  - night before morning when the line says 5 AM → 9 PM.
- Shots within a scene now overlap by 3 frames underneath (83ef04f). Before that, a cut sometimes rendered one black
  frame (the next video wasn't decoded yet). Run `blackdetect` on the final anyway.
- **Pin every approved shot as `file:`** before any text edit. The stock cache key includes a
  duration estimated from the narration, so editing a scene's text re-runs its stock search and the
  vision judge may pick something new.

**Check:** a contact sheet of every shot against its narration line.

## 8. Voice (ElevenLabs)

- Voice, model and language in front matter (DeveeKitchen: `ATYMJR0SnaN1mSrsnZEi`, `eleven_v4`,
  `te`), `narration_mode: per_scene` for Telugu.
- The narration cache key is the pronunciation-applied spoken text **plus the scene's id**
  (`narration_scene_N`, its position): changing display digits with the same `pronunciations` costs
  nothing; changing words re-buys that scene. **Inserting, splitting or removing a scene shifts every
  later id**, so later scenes can be bought again unless an older run left an entry at that position.
  (The tiffin split of scene 10 cost 901 chars, not the ~170 of the two changed scenes.) To add a visual,
  prefer changing a scene's layout over inserting a scene; if you must insert, do it late in the script.
- **Test the English words first:** buy one ~280-character line with every English word in the script
  (about $0.02) and transcribe it back with Scribe. Tea stall: office, full busy, commercial, cylinder,
  cooperative, dairy, packing, transport, spot and description all came back as English.
- Read `character_count` before and after each run and report the difference (tiffin: 483 chars for
  eight trimmed scenes, 160 for two review fixes).

## 9. Music, SFX

- One licensed or generated music bed (`--music-path`), ducked under the voice. It fades in over 0.5 s and out
  over the last 1.5 s (83ef04f). Before that it cut off hard. `music_gain_db:` (default 0) raises or lowers it; the
  default bed sits about 26 dB under the voice, which reviewers call too quiet.
- UI sounds are automatic: coin on each tally change (in/out pitch), swoosh on each cut from footage
  to a chart, a low hit on each `big_stat` number. `tally_sound: false` turns all of them off.
- Per-scene Freesound SFX (`sfx_provider`) stays off for breakdowns: generic per-scene effects fight
  the UI sounds.

## 10. Captions

- Karaoke captions burn as a transparent overlay (never `drawtext` for Telugu).
- Digits in captions come from the narration (stage 2). A long-spoken number never sits alone on a
  line (the builder merges it).
- Check a frame for formed conjuncts (క్యూ) and contrast (QA `caption_contrast`).

## 11. Hook, end screen, packaging

- **Hook:** `hook: {headline, sub, seconds}` on scene 1, a question with the headline number
  ("రోజుకి ₹12,000 వస్తుంది…" / "మిగిలేది ఎంత?"), gone by 3.5 s. No new scene.
  DeveeKitchen from 2026-11-30: keep it up over the ≈10 s stock-video open with timed `beats:`
  (up to 4, cap 12 s; syntax in `STOCK_EXPLAINERS.md`), each beat on the word that says it.
- **End screen:** the last `big_stat` with `align: top` and a viewer question
  ("ఇడ్లీ ప్లేట్ ఎంత?" / "మీ ఊరిలో? కామెంట్‌లో చెప్పండి"); the lower 60% stays clear for YouTube
  end-screen cards for the last 10–15 s.
- Description: sources, "AI చిత్రం" disclosure for generated stills, ODbL line for district maps.
- Share copy for reviewers: 720p H.264 CRF 24, AAC 128k, `+faststart` (≈ 50 MB for 8 min).

## 12. Render, frame review, outside review

- Run detached with the memory cap (`RENDERING.md`). The chunk and caption caches make a one-scene
  fix a ~11 min re-run; the footage judge is most of the rest.
- **Frame review checklist** (grab frames at each change, don't trust playback):
  - calculation → result → tally order in every calc scene;
  - chart elements appear with their words; nothing on screen before it is said;
  - labels don't collide; the map fills its plate;
  - every shot fits the setting; no shot repeats a prop in the next scene;
  - end card clear of the end-screen zone; hook visible by 1 s.
- **agy review of the share MP4** through Multi-CLI (see "Second QA at every stage"), before the owner
  watches it; verify each finding on frames and audio.
- **Outside review:** send the share copy, then **verify every claim on frames before fixing.** In
  the tiffin review, 5 claims were wrong (a "₹16" typo that read ₹15, a "superscript 6" that
  was the ో vowel sign, bar proportions that were right, a mid-count frame, a tally that already
  left before the city scenes). Fix the rest; say which you did not and why.
- Copy `final.mp4` to `videos/<date>/<slug>/<slug>.mp4`; keep older cuts named for what was wrong.
- **Lessons from the Swiggy biryani video (2026-11-30 → 12-01):**
  - The **tally chip counts from the last scene that declared a tally**, and in a typographic scene (no calc) it
    jumps 0.3 s after the cut. A tally on a bar_compare/waterfall reveal scene shows the answer at the cut and its
    delta is measured against an unrelated earlier scene: leave the tally off such scenes. A label is shown from
    the cut while the number still shows the old value, so pick labels true for both (e.g. "మిగిలింది").
  - **A cue word spoken twice in a scene fires on the first** ("Swiggy" in "Swiggyకి సుమారు ₹113" fired the
    −₹63 step 6 s early; "యాప్" in sentence 1 fired bullet 4). Cue a word unique to the right sentence ("మిగతా",
    "ఆర్డర్లలో"). Every chart item needs a cue that is actually spoken, or it shows at the start (QA `cues`).
  - **`safe_area` does not catch clipped text**: check the end card headline and every calc row on a full-res
    frame (long labels wrap and clip). A `text_overflow` gate is planned (`docs/plans/2026-11-30-cue-text-animations.md`).
  - **Real spend** is in `/mnt/data2/video-editor-data/outputs/projects.db` → `cost_lines` (`status` cached vs
    success); the QA `cost` line compares estimate with estimate. Re-renders on the same job id buy only changed
    narration scenes.
  - Per-scene word times (cues and SRT) drifted ~0.035 s per scene, +0.45 s by scene 14, because MP3 header lengths
    include encoder padding; fixed in f47b388 (decoded lengths). Re-render older per-scene videos to fix their SRT.
  - `hook:` beats are a fixed dark card at 38% height, timed in seconds, ≤ 12 s: fine over footage, wrong over
    big_stat headlines, illustrations or the end-screen zone.
  - A chart's first item shows 0.4 s after the cut by design ("no empty opening"); only its value label waits
    for its cue. Bars reveal in listed order, so an item cued earlier than the one before it pulls that one in.
  - The big_stat rule sat on Telugu descenders ("కోట్లు") until 15185d7; check headlines with ్ల/్ట-type
    subscripts on a frame.
  - Versions on one job id cost $0 unless narration changes (v2–v11 of this video: $0.0335 total, one line).

**agy QA, practical notes:** a long brief over a 5-min video timed out once (15 min); "keep it efficient: sample
frames around these timestamps" plus a short do-not-flag list finished in ~4 min. agy was wrong 3 times in 12
reviews ("different voice", "% not underlined", a 0.14 s "silence"), so crop or measure before fixing.
Final cuts live in `creative_repos/video-projects/videos/<date>/<slug>/` (mp4s gitignored); the
`creative_bundle` snapshot never carries renders.
