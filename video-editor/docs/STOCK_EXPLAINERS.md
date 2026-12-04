# Stock-first explainers and business breakdowns

Additions to `ve explain` scripts, built 2026-11-12 for business-breakdown
videos that show every rupee on screen, as the reference format does (a
Telugu YouTube business breakdown). First production use:
`../video-projects/videos/2026-11-12/chai-stall-breakdown/`.

For the order to build one in, and the rules learned so far, start with
[`EXPLAINER_PLAYBOOK.md`](EXPLAINER_PLAYBOOK.md). This file is the syntax reference.

## Stock footage scenes

```yaml
## Scene 3 — Milk at five
visual: footage
query: milk boiling india          # English stock search
image: milk boiling in a steel pot on a roadside stall, documentary photo
narration: ...
```

- **Order of attempts.** A footage scene asks the stock chain for a clip
  first (`provider: stock`). The chain is `assets.stock_video_chain`, default
  Pexels then Pixabay. Coverr (now 401 without a key) and Mixkit (404) are
  opt-in until fixed.
- **Vision check.** A model (the router's `critique` task, Gemini Flash, about
  $0.0005 a frame) checks each clip's middle frame. Does it show the query?
  Is a brand or logo readable? The stock licences forbid recognisable
  trademarks. A rejected clip makes the scene try again. (Owner rule
  2026-12-01: readable brands in stock are acceptable for this channel, so
  hand-picked `file:` shots with brands are fine; the automatic judge still
  rejects them — making that check optional is a follow-up.) Libraries take turns
  (Pexels, Pixabay, Pexels #2, ...), with up to 3 picks each
  (`MAX_TRIES_PER_LIBRARY`). Each retry passes `exclude_ids` (clips rejected for
  this shot plus clips already used), so the search moves down its result list
  instead of returning the same top hit. Only a scene left without a clip
  renders its AI `image`.
- **No repeats.** A stock clip or photo (library + id) appears at most once in a
  video. A repeat is rejected without a judge call ("already used in this
  video"). In the tiffin video, one dosa clip had come back for four shots.
- **Judge budget.** The router stops at `max_llm_attempts_per_job` (default 50).
  The footage pass raises it for its own judge to video shots × 3 × libraries +
  10. Before that change, 12 tiffin clips went unjudged once the budget ran out.
- **Thin subjects.** Pexels and Pixabay have little South Indian tiffin footage
  (idli, dosa, wet grinder, sambar). The judge correctly rejected North Indian,
  Thai and Korean stalls, a cement mixer and pottery, so 13 of 35 tiffin shots
  became AI stills. For those subjects, make Flow stills through Claude in
  Chrome (below) or accept labelled AI stills.
- **Cost gate.** The gate prices both the clip ($0) and the fallback still
  (the worst case).
- **Report.** The run writes `footage_report.json`, and the `footage` QA line
  fails on a stock clip that could not be judged.
- **Queries.** Be specific. "gas stove flame" found a home kitchen hob, while
  "chai boiling stove" fits a roadside stall.
  Indian-specific nouns help ("darshini", "tiffin", "wet grinder batter"). Stock
  photos (`photo:` shots) often beat clips for places and objects; LPG cylinders
  and a Charminar road were among the best tiffin picks.

## Several shots in one scene

```yaml
## Scene 2 — The counter
visual: footage
image: a busy south indian tiffin centre counter, documentary photo   # fallback for every shot
shots:
  - {query: idli steaming restaurant india}
  - {photo: south indian tiffin centre counter}
  - {query: dosa tawa cooking, image: a dosa on a hot tawa documentary photo}
narration: ...
```

- **One of three per shot.** (`file:` is covered in the next section.) `query:` is a stock video, searched through the same
  chain and checked by the same vision judge as a single-query scene. `photo:`
  is a stock photo, fetched by the same search that a map's `image_query` uses
  (`provider: stock`, a `.jpg`, free; there is no vision check and no second
  library to try). A shot may add its own `image:` AI fallback; otherwise the
  scene's `image:` is used. A script is refused when a shot has neither, has
  both `query` and `photo`, has a stray key, or when the scene also has a
  top-level `query`. A scene with only `query:` works exactly as before.
- **Commas.** Inside `{...}` a comma ends a value, so keep prompts comma-free
  (or write the shot as a block map).
- **Timing.** The scene's length (its narration) is split evenly across the
  shots, in order, with hard cuts on frame boundaries. Each shot is muted and
  scaled to cover the frame. A clip shorter than its slot loops and a longer
  one is cut off at the slot. A photo drifts slowly (zoom 1.0 to 1.08, a slight
  pan, direction alternating shot by shot). There are no crossfades.
- **Overlays.** The tally chip, calculation card, labels and captions are
  unchanged and span the whole scene.
- **Requests and cost.** Shot `n` of scene `scene_3` is `footage_scene_3_n`; its
  fallback still is `footage_scene_3_n_fallback_image`. The gate prices each
  shot ($0 for stock) and each fallback (the worst case). Only the shots that
  end without stock media render their still. Narration ids and prompts
  (`narration_scene_3`) do not change, so cached voice is reused.
- **Report.** `footage_report.json` has one row per shot, with `shot`,
  `asset_id` and `kind` (`video` or `photo`) added to the usual fields.

## Flow stills through Claude in Chrome

`file:` is a third shot kind, for media you made yourself:

```yaml
shots:
  - {file: flow/scene1_shot0.webp, ai: true}   # a Flow still
  - {file: clips/counter.mp4}                  # your own clip
  - {query: dosa tawa cooking, image: a dosa on a hot tawa documentary photo}
```

- **Rules.** `file:` is a path relative to the script's folder (absolute is
  fine): an image (`png`, `jpg`, `jpeg`, `webp`) or a clip (`mp4`, `mov`,
  `webm`). The script is refused when the file is missing, is a symlink or
  directory, or has another extension. A shot has exactly one of `query`,
  `photo`, `file`; `ai:` (default `false`) is only allowed with `file`. A file
  shot needs no `image:` fallback and has none.
- **How it runs.** The file goes through the `local_media` provider (a copy,
  $0, no image quota). It is never vision-judged, never retried on stock
  libraries, never checked against stock ids and never replaced by an AI
  still; a file that vanishes before the run is a hard error. Images drift like
  stock photos; clips are muted, cover the frame and loop or cut to the slot.
  WebP is fine (Chrome draws it). Replacing the file changes its cache key, so
  the next run picks up the new one.
- **`ai: true`** puts the script's `ai_label` pill on the still, like any AI
  fallback. On a video it is only recorded (`ai: true` in the report): the pill
  is not burned into video.
- **Report.** `footage_report.json` rows for file shots have `source: "file"`,
  `kind` (`image` or `video`), `file` and `ai`. `footage_check` counts them as
  fine ("2 own file").

Free Google Flow stills (Nano Banana, 0 credits) come from Claude driving Flow
in your own Chrome through the Claude in Chrome extension. flow-mcp's hidden
Chrome broke when Flow renamed its agent toggle, and `flow_image` / `agy_image`
are no longer in the automatic image chain (`poyo_ai` → `openrouter` →
`fal_ai`); they stay in the code and can be named with `--image-provider`.

1. Claude opens a Flow project in your Chrome and picks **Image** mode and
   **Nano Banana**; the cost line reads 0 credits.
2. It enters each shot's prompt and generates.
3. It downloads the results as files (not screenshots) into the video folder,
   e.g. `flow/scene1_shot0.webp`.
4. The script points `file:` at them with `ai: true`. Flow images carry a small
   sparkle mark bottom-right; keep `ai: true` so the pill covers it and the
   viewer is told the shot is generated.

Gotchas (tiffin, 2026-11-26):

- **One prompt at a time.** A prompt typed while another is generating is
  dropped; wait for the tiles before the next one. Each prompt gives two
  variants (`x2`); keep the better one.
- **Downloads.** Chrome allows one automatic download per site and then
  silently blocks the rest. Ask the owner to allow "download multiple files"
  for flow.google.com (the blocked-download icon in the address bar) once, then
  download every tile as a file.
- **Check at full size** for garbled text, extra fingers and a prop repeated
  across neighbouring scenes, and log each prompt in `flow/prompts.md`.
- Photos and stills drift 1.00 → 1.10 with an alternating pan, so a 3–9 s
  still does not read as static.

## The running tally (a cash box)

```yaml
tally: {label: గల్లా పెట్టె, value: -1488}
```

- **Where it shows.** Any scene may declare a tally. A chip in the top-left
  counts from the last declared value to this one, with Indian grouping and a
  true minus (`−₹1,488`). Negative values are red and positive ones green,
  step by step. The change that moved it (`−₹324`) shows under the total.
- **Checked when read.** A bad tally fails when the script is read.

## Checked calculations

```yaml
calc:
  - {label: పాలు, expr: "24 L × ₹62", amount: -1488}
  - {label: ఒక కప్పు ఖర్చు, expr: "₹2,668 ÷ 400", amount: 6.67, in_tally: false}
```

- **The card.** A top-right card that appears just before its first row and
  grows as rows are added.
- **Timing.** Each row plays in order: its expression appears when its first
  number is spoken (within 6 s before the amount), then `= amount` appears
  when the amount is spoken, and the tally counts 1.0 s after the scene's last
  `in_tally` result, never before it. Rows match amounts by exact digits, each
  searching after the row above, so two equal amounts land where each is said.
  A row holds at least 1.6 s even if it is the scene's last word.
- **Coin and pill.** Each tally change plays a short synthesized coin at the
  count (`coin_in` up, `coin_out` down, −4 dB). The count takes 0.9 s and the
  `+₹12,000` / `−₹4,218` pill lands when it ends, so a paused frame never shows
  the pill beside an intermediate balance.
- **UI sounds.** A soft swoosh marks each cut from footage to a chart and a
  low hit lands on each `big_stat` number (`swoosh.wav`, `hit.wav`, synthesized
  by `python -m video_editor_core.sfx_synth`). `tally_sound: false` turns off
  the coin, swoosh, hit and card pop together.
- **Card pop.** Each map photo card (`cards:`) gets a soft ~120 ms pop
  (`pop.wav`, a sine blip with a small upward pitch glide, about -4 dB under
  the narration) at scene start plus that card's entry time, read from the
  card's own `data-card-start` markup so it never drifts from the animation.
  `card_sound: false` in the front matter silences only the pops;
  `tally_sound: false` silences them with the other UI sounds.
- **Arithmetic checks.** All of these are checked before anything is paid
  for:
  - every `expr` is evaluated from its own numbers and must equal `amount`, to
    the rupee or to the shown decimals (`%` rows compare against the ratio);
  - a bare figure must equal its amount;
  - a scene's tally must move by exactly the sum of its `in_tally` rows.
- **Quote expressions.** Inside `{...}` a comma ends the value, so
  `₹3,081 ÷ 5` would arrive as `₹3`. A row with stray keys is refused with
  that hint.


- **Icons on rows.** Every cost or actor can carry `icon: <name>`: calc rows
  (`{label, expr, amount, icon}`), ledger `rows`, waterfall `start` / `end` /
  `steps` items and sequence steps. Plain charts that regular people read: one
  icon per cost (a gas cylinder beside gas). An unknown name fails when the
  script is read and lists the names. Available: `wheat`, `flame`, `store`, `users`, `package`, `zap`, `file-badge`, `clock`, `milk`, `leaf`, `coffee`, `cup-soda`, `indian-rupee`, `factory`, `truck`, `calendar`, `cloud-rain`, `user`, `hand-helping`, `sprout`, `briefcase`, `candy`; original DeveeKitchen line icons `lpg-cylinder`, `tea-glass`, `sugarcane`.
- **Sticker icons (`icon_style: sticker`).** Front matter `icon_style: line|sticker`
  (default `line`, so existing scripts do not change) picks the look of every
  `icon:` (calc/ledger rows, waterfall bars, sequence steps, `big_stat`,
  `bar_compare`). `sticker` is the DeveeKitchen set in
  `packages/core/src/video_editor_core/icons/sticker/`: 64x64 flat colours, a white
  keyline and a drop shadow, about 1.5x the line size, colours kept (no tinting).
  Names: `tea-glass`, `cup-soda`, `milk`, `truck`, `store`, `lpg-cylinder`,
  `sugarcane`, `candy` (sugar cubes), `leaf`, `factory`, `calendar`, `indian-rupee`
  (gold coin), `farmer`, `helper`, `plucker` (woman with a back basket, replaces
  the sprout). Claude Code Shorts set (2026-12-03): `token-coins`, `broom`,
  `context-meter`, `flame`, `robot-helper` (pop and draw-in only; no idle loop or line alias yet). The three people also exist in line mode as aliases (`farmer` =
  `user`, `helper` = `hand-helping`, `plucker` = `sprout`), so flipping
  `icon_style` never breaks a script. A name missing from the chosen set fails
  when the script is read and lists that set's names (line-only icons such as
  `coffee` are not stickers). In sticker mode the icons animate, all CSS keyframes
  started from the row's own reveal time (its cue word), so they are frame-exact
  and seekable:
  1. **Pop:** every icon scales 0, 1.14, 1 with a -14, 3, 0 degree rotate over
     0.45 s when its row/step/bar appears.
  2. **Drawn in:** the white keyline traces in (0.5 s) while the colour fades
     in just behind it. (Line mode with `icon_motion: true`: strokes draw on.)
  3. **Idle loops** after the entrance: steam on `tea-glass`, a flame flickering
     beside the `lpg-cylinder` valve, 7 degree sway on `leaf`/`plucker`/`sugarcane`,
     a bob on `truck`, a 2.5% breathe on `farmer`/`helper`.
  4. **Coin drop:** a waterfall `end` item gets a gold coin 0.3 s after it appears;
     it bounces once and the icon squashes on landing, with a coin sound at
     that landing time (the tally coin WAV, silenced by `tally_sound: false`).
     `coin: false` on `end` opts out. A calc/ledger row with `coin: true` does
     the same, 0.3 s after its amount lands.
  5. **Pulse on the word:** a waterfall step/start/end with a `cue` swells 1,
     1.16, 1 and sends a red (#E0283F) ring outward once, 0.4 s after it
     pops (after the coin on an `end` item). Calc rows have no cues, so they only pop.
  `icon_motion: false` keeps sticker icons still; `icon_motion: true` animates line
  icons too (pop, stroke draw-on, sway/bob/breathe; no steam or flame).
- **Paise.** A calc `amount` such as `-4.20` or `0.12` shows `₹4.20` / `₹0.12`.
  A `tally` value may be fractional (`15` → `10.80` → `5.57`); once any tally in
  the script is fractional every chip shows 2 decimals (whole-number scripts
  are unchanged), and a scene's cash rows must match its tally move to the paisa.
  A waterfall shows 2 places once any step has a fraction, or set `decimals:`.

## Hook and cost checklist

```yaml
---
progress: ["పదార్థాలు · Ingredients", "గ్యాస్ · LPG", "అద్దె · Rent"]   # front matter
---
## Scene 1
hook:
  seconds: 10
  beats:
    - {at: 0, headline: "రోజుకి ₹12,000 వస్తుంది…", sub: "మిగిలేది ఎంత?"}
    - {at: 4, headline: "అయితే ఖర్చు?", sub: "రోజూ ఎంత పోతుంది?"}
    - {at: 7, headline: "మిగిలేది…"}
## Scene 5
progress: "గ్యాస్ · LPG"
```

- **Hook.** A question panel over the scene's first `seconds` (1–12, default 3),
  centred at 38% height, clear of the tally and captions. It adds no narration,
  so it costs nothing and does not renumber scenes.
- **Timed beats.** `hook` may carry a `beats:` list of up to four text beats.
  Each beat has an `at` (seconds from scene start), a `headline`, and an optional
  `sub`; it shows from `at` until the next beat's `at`, and the last beat runs
  until `seconds`. `at` must be at least 0, strictly ascending, less than
  `seconds`, and the first beat must be `at: 0`. A plain `headline`/`sub` without
  `beats` is one beat at 0; do not give both forms in the same hook.
- **Checklist.** A scene with `progress:` shows the front-matter list under the
  tally: earlier steps ticked, the current one highlighted, later ones grey. The
  label must be one of the list's labels.

## Cue-tied text beats

The hook card is timed in seconds and sits in one fixed place. To make a line
land *on a word* anywhere in a typographic (not ledger) or footage scene, use a
scene-level `beats:` list (up to 6). It adds no narration, so it costs nothing
and does not renumber scenes; only scenes that use it re-render.

```yaml
## Scene 2
visual: typographic
layout: big_stat
headline: ₹351
beats:
  - {text: "₹40 కూపన్ · చివర్లో", cue: "కూపన్", sub: "చెక్అవుట్ దగ్గర"}
  - {text: "₹2 → ₹17.58", cue: "పదిహేడు", style: counter}
## Scene 9
visual: footage
beats:
  - {text: "₹63 లోపే", cue: "లోపే", style: tag}
  - {text: "₹24 < ₹50", cue: "మాత్రమే", style: tag}
  - {text: "≈ ₹12 మాత్రమే", cue: "పన్నెండు", until: "చివరికి"}
  - {text: "నష్టం", cue: "నష్టం", style: stamp, place: bottom_right}
```

- **Timing.** `cue` is a spoken phrase. Beats resolve in listed order, each
  after the previous beat's word, so a word said twice cues the second beat on
  its second occurrence. A beat shows until its `until` phrase, the next beat
  in the same place, or the scene's end. Consecutive `tag` beats in one place
  sit in a row and stay together until the next non-tag beat there.
- **Styles.** `pill` (cream and ink, default), `tag` (small, several in a row),
  `stamp` (ink red, slight tilt, short pop), `counter` (`text: "₹2 → ₹17.58"`
  steps the number up over 1 s). Motion is a calm fade with an 8 px rise.
- **Places.** `below_headline` (the big_stat default) sits in a fixed slot under
  the headline and sub, inside the big_stat itself. `bottom_left` /
  `bottom_right` sit above the captions. `under_calc` (the footage default when
  the scene has a `calc`) sits under the calc card. `top_band` stays in the top
  40%, under or beside the tally and left of the calc card; on a big_stat it
  needs `align: top` (the end card) and joins the headline block. Every place
  stays inside the safe area, clear of the tally chip, progress strip, calc card
  and big_stat headline; on a typographic scene the chart or headline is
  confined above (or below) the beats. That can shrink a chart a lot (a waterfall
  went to ~55% for one small tag): when the beats sit in empty space, set the
  scene key `beats_overlay: true` to keep the chart full size, then check a frame. In the film's last 20 s beats keep to
  the left half (YouTube end screen) and stack rather than overlap. A beat with
  no room is dropped with a warning, never a crash.
- **Checked.** Malformed beats fail when the script is read. The `cues` QA gate
  fails a beat cue the scene never speaks (or speaks only before the previous
  beat: `(out of order)`) and an unspoken `until`.

## Cue order and repeated cue words

A chart or sequence matches each item's cue to the phrase's *first* spoken
occurrence. When the narration says a cue word before its item (the waterfall's
"Swiggy" step fired on the first "Swiggy", 6 s early), add `cue_order: ordered`
to the scene: each item's phrase is then searched after the previous item's
word. It is opt-in because some scripts list items in a different order from
the narration (Swiggy scene 10 speaks bar 2 first). Under `ordered`, an item
that only resolves out of order fails the `cues` gate. The `advisories` check
lists every cue phrase a scene speaks more than once (`scene_10: 'Swiggy' x2`):
use a longer phrase or `cue_order: ordered`.

## Sequence focus and highlights

```yaml
layout: sequence
focus: true
steps:
  - {label: "ఆర్డర్లలో 60% వాటా", cue: "ఆర్డర్లు", highlight: ["60%"]}
  - {label: "లాభంలో 28% మాత్రమే", cue: "లాభం", highlight: ["28%"]}
  - చివరికి మిగిలేది తక్కువ
```

`focus: true` greys each step once the next one lands; `highlight` underlines
substrings of a step's label as it lands (each must appear in the label). The
connector between dots never hangs above step 1.

## Text overflow gate

`text_overflow` probes every scene just before its end (when every calc row and
chart item has landed) with `hyperframes inspect` and fails on text that wraps
and clips inside its box or runs off the canvas, naming the scene and the text.
It catches what `safe_area` cannot: a full-canvas typographic layer passes the
safe area while its nowrap headline runs off the right edge.

## Closing ledger

```yaml
visual: typographic
layout: ledger
heading: ఒక రోజు లెక్క
rows:
  - {label: పాలు, amount: -1488}
  - {label: అమ్మకం, amount: 6000}
total: {label: రోజుకి మిగులు, amount: 4512}
```

Rows appear in turn, then a ruled total that must be the sum of the rows.
It sits high enough to clear the captions.

## Narration for languages Whisper times badly

`narration_mode: per_scene` voices each scene as its own clip, joins the clips
with a 0.45 s pause, and lays out scenes and words from the measured lengths.
No recogniser runs, so timing is exact. Use it for Telugu: Whisper (turbo and
large-v3) skipped whole passages.

- **Sarvam.** It bills each call as at least 1,000 characters, so ten scenes
  cost ten blocks.
- **ElevenLabs.** It bills by the character, so per-scene costs the same as
  one call.
- `voice_pace` reaches Sarvam as `pace` and ElevenLabs as `speed` (0.7–1.2).
- Spell numbers for the voice with `pronunciations` (`"₹1,488": వెయ్యి ...`).
  Captions keep the digits. The same spoken forms weight the words inside a
  scene, so list every number the narration reads out.
- **Word timing inside a scene.** Words are spread over the clip by spoken
  length, and each phrase end (a word ending `. ? ! , ;`) is pinned to a
  silence found in that clip with `silencedetect`. The pins are matched in
  order and globally cheapest (dynamic programming): a phrase end may stay
  unmatched (a comma often has no pause, a sentence end costs more to skip), a
  pair more than 1.5 s from its proportional estimate is rejected, and unused
  pauses are ignored. A comma spoken without a pause therefore cannot steal the
  next sentence's pause and push the rest of the scene late.

## AI image labels

Flow and agy stills carry Google's sparkle. It is an AI-provenance mark, so it
is not erased: an "AI image" pill is drawn over that corner (front-matter
`ai_label` sets the text; `""` turns it off). Say "AI-generated images" in the
description too, because a mask or crop can hide the pill.

Every AI-generated still gets the pill, whichever provider made it (Flow, agy,
PoYo, OpenRouter, fal, Replicate; the set is `LABELLED_PROVIDERS` in
`ai_label.py`), including the fallback stills of `shots:` scenes. Stock clips and
photos are never labelled. (2026-11-25: the set once held only Flow and agy, so
the PoYo stills of the tiffin video shipped unlabelled.)

## Music bed

The bed is mixed under the voice with speech ducking at -14 dB (before ducking).
It fades in over the first 0.5 s and out over the last 1.5 s of the video, so
the track no longer cuts off at the end. Front matter `music_gain_db` (default
`0`, range -40 to 20) is added to that -14 dB: `music_gain_db: 8` raises the bed
8 dB, `-3` lowers it. At `0` the level is unchanged; only the fades are new.

## Captions

The burn renders the captions on a transparent HyperFrames page with **no base
video**, as an RGBA PNG sequence in ~30 s chunks (Chrome's cost grows with the
clips on the page), and FFmpeg overlays frame N on frame N of the mixed video
(`h264_nvenc` when available, else `libx264`; audio copied). Embedding the 600 MB
video in the page took 112 min and timed out. If the HyperFrames render fails,
Latin captions may fall back to FFmpeg; Telugu and other complex scripts raise
`ComplexScriptRenderError`, because `drawtext` cannot shape them.

Landscape (16:9) captions sit in an 84–93% band, centred near 89%. Portrait
captions stay at 72%, above the Shorts and Reels interface.

## Costs seen

| Video | Spend |
|---|---|
| Chai-stall pilot, Sarvam (three renders) | ≈ $0.42 |
| Chai-stall, ElevenLabs re-voice | ≈ $0.12 |
| Chai-stall, calculations rewrite | ≈ $0.12 |
| Godavari map reel | $0.14 |

A new 90–160 s breakdown costs about $0.23: ElevenLabs $0.12, music $0.10,
stills free via Flow.
