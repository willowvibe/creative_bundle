---
name: deveekitchen-video
description: >
  Use when planning, scripting, building, packaging, uploading or scheduling any DeveeKitchen
  (@deveekitchen, Telugu "food, explained") video: long food-economics/food-history explainers,
  district food map Shorts, How It's Made, cut-downs. Holds every owner rule for the channel:
  the gated path and per-video checklist, the script gate (hook, complete economics, facts), the 3–5
  minute length, the 10-second stock-video hook, good stock video, AI image watermark clean-up, the AI image policy, voice, captions, thumbnail style, metadata,
  the Studio upload checklist and publishing slots.
---

# DeveeKitchen video

The owner's rules for every DeveeKitchen video, gathered in one place (2026-11-30). Engine commands run from
`/mnt/data2/git_repos/creative_repos/video-editor` (`uv run ve explain ...`). Content lives in
`/mnt/data2/git_repos/creative_repos/video-projects/videos/<date>/<slug>/`.

Read these before you start; this skill points at them and does not repeat their detail:

| Doc | What it holds |
|---|---|
| `video-projects/docs/channels/deveekitchen.md` | Channel kit: About, keywords, playlists, upload defaults, formats, slots, **pipeline table** |
| `video-projects/docs/superpowers/specs/2026-11-14-deveekitchen-first-3-videos-design.md` (Rev 4) | Strategy, QA gates, visual policy |
| `video-editor/docs/EXPLAINER_PLAYBOOK.md` | The 12-stage order for long explainers, rules learned the hard way |
| `video-editor/docs/MAP_SHORTS.md` | Map listicle Shorts recipe |
| `video-editor/docs/STOCK_EXPLAINERS.md` | `ve explain` script syntax (`hook:`, `shots:`, `tally`, `calc`) |
| `video-projects/docs/research/yt_trend_scan.py` | Outlier scan for picking topics (key in `research-engine/.env`) |

Reference builds: long `videos/2026-11-25/tiffin-centre-teardown/`, Short `videos/2026-11-26/district-food-map/`;
the newest long with every current rule (spoken hook, sticker icons, gated path end to end) is
`videos/2026-12-01/tea-stall-anna/`.

## 0. The path to a good video (owner rule, 2026-11-30)

Every video goes through these gates in order. Copy `checklist.md` (next to this file) into the video folder
as `checklist.md` at the start and tick it as you go; a gate is passed only when every line under it is
ticked or marked n/a with a reason. **Nothing paid (voice, AI images, music) is bought before gate 4.**

| Gate | Passed when | Section |
|---|---|---|
| 1 Topic | trend-scan evidence + pipeline slot + owner's pick | §1 |
| 2 Facts and economics | number model complete and tested, every number sourced and dated | §1, §2a |
| 3 Script | hook, story arc, narration and close pass the script gate | §2, §2b |
| 4 Screen plan | stock video found and pinned for every present-day shot, AI shots listed with prompts, hook beats written | §3, §4 |
| 5 Owner read | Sarvam second read applied, owner approves the script | §2 |
| 6 Build | voice bought, AI images generated and cleaned (watermarks), music, render | §4, §5 |
| 7 Review | frame review + owner watches with sound | EXPLAINER_PLAYBOOK §12 |
| 8 Package and ship | thumbnail, `publish.yaml`, Studio checklist, schedule, record | §6–§9 |

## 1. Pick the topic from data

- Rerun the trend scan and rank by views ÷ subscribers before proposing an idea. Check the pipeline table in
  the channel kit first: it says what is made, scheduled and next.
- **Check the exact angle isn't already done in Telugu** (last ~90 days, long and Shorts): search the working
  title's question and read the top competitors' descriptions and chapters. If a Telugu video already answers
  the same question, find a different question on the same topic before building anything. (2026-11-30:
  "how much does a biryani point owner keep" was a 20-day-old 1M-view Nihar Explains video with our exact
  structure and sources; we switched to "who gets how much of a ₹351 Swiggy order".)
- **Length: keep long videos 3–5 minutes** (owner, 2026-11-30). Cut the story to the 3–4 numbers that
  decide it; a beat that doesn't move the answer goes. Shorts stay 45–60 s.
- Lanes: Food, Explained (3–5 min teardown/history), District Food Map (45–60 s Short), How It's Made
  (Short → long), Cut-downs (Short from the long's strongest beat, 2–3 days after it).
- Numbers before the script: build the number model (`tally.py`-style, with tests), then write the story the
  numbers tell. Every number is sourced and dated; estimates are labelled అంచనా on screen.

## 2. Script and language

- **Spoken Telugu, not book Telugu (owner rule, 2026-12-01).** Write the way a Hyderabad/Andhra person talks to a
  friend at a tea stall, not the way a newspaper or textbook writes. The narration may be "correct" and still fail:
  v10 of the Andhra Short passed Sarvam's bookish check with 0 flags and the owner still called it book Telugu.
  - Use the English words people really say in Telugu speech: profit, monthly, office, customer, rent, sales,
    daily, total, loss, cup, shop. Prefer them over the formal Telugu word nobody says (లాభం is fine, ఆదాయం usually
    isn't; "నెలకి" or "monthly", not "మాసానికి").
  - Spoken verb endings and contractions: చేస్తాడు / చేస్తున్నాడు, ఉంది / ఉందా, అంట, కదా, మరి, అసలు, ఏంటి, చూస్తే,
    అనుకున్నా; drop the written forms (చేయుచున్నాడు, ఉన్నది, మరియు, కావున, అనగా).
  - Talk *to* the viewer: మీరు/మనం, questions, "ఒక్క నిమిషం", "ఇక్కడే ట్విస్ట్". No narrator voice-of-god lines.
  - Short spoken sentences; a fragment is fine when people speak that way ("రోజుకి 400 కప్పులు. 400!").
  - Check it twice: Sarvam in **spoken mode** (rewrites every line into casual spoken Telugu, not only bookish
    flags) and agy, then the owner reads it aloud. The owner's ear decides.
- **Conversation hook at the start, the end, and between if needed (owner rule, 2026-12-01).** Open with a small
  first-person story, like talking to a friend, that sets up the question. Owner's example:
  "నేను మా ఆఫీస్ బయట ఒక టీ స్టాల్ అన్నని చూస్తుంటా, continuous గా busy. ఆ అన్న అసలు monthly ఎంత profit
  చేస్తాడు?" Come back to that person at the end (the answer, said to them or about them), and use a short
  return to them mid-video when the story needs a breather ("అన్నని అడిగితే నవ్వాడు…"). Keep it honest: a
  composite or imagined person is framed as "అనుకుందాం / ఒక అన్న", and every number stays an అంచనా from the model,
  never put in a real person's mouth unless they really said it. A real chat with a real owner (recorded with
  their OK) beats any written one.
- English only in titles and the second line of descriptions (spoken English words inside Telugu narration are
  fine, see above).
- **Sarvam second read** before buying any voice: a blind read that flags bookish or translated-sounding
  lines; then the owner reads it. The owner's read is the gate.
  Run it with `cd video-editor && uv run python scripts/narration_check.py <video>/script.md` (3 runs, a flag
  needs 2 votes; writes `<video>/review/narration_check.md`). Rewrites are hints: apply the real ones in your own
  words, skip rewrites identical to the original, and log what you applied under the report. Outside reviews
  (another AI, a friend) go through the same Sarvam read before the owner sees the final text.
- **Chart render check before the voice:** the script loader does not catch render-time errors (an extruded
  `bar_compare` rejects negative values; use a `waterfall` that ends below zero instead). Run `chart_check.py` (§2b)
  on every script before anything is bought.
- **Shorts: hook pass first** (`social-media-skills:hook-writer` mechanisms + vidIQ `keyword_research`
  wording): 6–8 hooks, scored; lead with the viewer's gain or the stake; whatever the hook promises appears
  on screen. Give the owner the top 2.
- Plan the hook and end screen with the script (adding a scene later re-buys narration).
- Close with a comment question in natural Telugu and the next part ("వచ్చే వీడియోలో తెలంగాణ చూద్దాం").

### 2a. Complete economics (any video that talks money)

The viewer must be able to rebuild the answer from what is on screen. Before the script is written:

- **Revenue:** units a day × price, with the source for both (menu photos, listings, news).
- **Every cost line:** ingredients per unit, fuel (LPG), rent, wages, power/water, licences, packaging,
  wastage, and the owner's own time. A missing line is a wrong answer; say "n/a" only with a reason.
- **Per unit → per day → per month**, and the **break-even** (units a day to cover fixed costs).
- **One sensitivity:** what moves the answer most (gas price, rent, price per plate), shown as a what-if.
- **One comparison** that gives scale (another city, a salaried job, a bank FD) where it helps.
- The model is code with tests (`tally.py` + `test_tally.py`); the script quotes its output, never mental maths.
- Round modelled prices to whole rupees, as a menu would, so on-screen cards add up after rounding.
- Name the weakest inputs (no public rate card, one listing, undated) in `research.md` and say them as అంచనా.
- Every estimate is called అంచనా on screen and in the description. No business or financial advice.

### 2b. Script gate (before any voice or AI image is bought)

Score the script against this list; fix and re-check until all pass:

- **Hook (first 10 s):** a concrete number or stake + a question the video answers; no greeting, no channel
  intro, no "ఈ వీడియోలో…". Written as spoken line + overlay beats + first shot together. For Shorts, run
  the hook pass (6–8 hooks, scored, top 2 to the owner).
- **Story arc:** question → what it looks like → the money, step by step → the surprise (the number people
  get wrong) → the answer → what decides it → comment question. Each scene moves the answer forward; a scene
  that only repeats goes.
- **Open loop:** tease the surprise early ("చివర్లో ఒక సంఖ్య మిమ్మల్ని ఆశ్చర్యపరుస్తుంది") and pay it off.
- **Facts:** at least one fact per minute the viewer didn't know (history, a GI tag, a law, a real price);
  every fact has a source in `research.md`.
- **Narration:** spoken, everyday Telugu (§2: the words people really say, English ones included), short sentences
  (≤ 15 words), numbers said the way people say them (`pronunciations:`), no filler. Read aloud once for rhythm.
- **Conversation thread:** a first-person hook about one person (§2), the same person back at the end, and a short
  return mid-video if the story needs it.
- **Charts a regular person gets in one look (owner rule, 2026-12-01):** no line charts or axis-and-gridline
  charts. Use pictures of the thing: icon rows (`array`/`waffle`, 1 icon = N cups), bars with an icon on each
  bar, a waterfall whose steps carry an icon, a counter, a big number. **Put an icon next to every cost and actor**:
  gas cylinder for LPG, a rider for delivery, a milk packet or can for milk, a tea glass for cups, a shop for rent,
  a person for the helper, a calendar for days, a clock for hours, a rupee for profit. One idea per chart, few
  labels, plain words (English labels per the on-screen-language rule). Ask "would my mother get this in 3 s?".
  **IMPORTANT, icon look (owner rule, 2026-12-02): `icon_style: sticker` on every explainer.** This covers longs, Shorts
  with charts, any lane and any channel: the playbook makes it a rule for every `ve explain` video. The stickers are
  full-colour with a white keyline: farmer, helper, plucker, tea-glass, milk, lpg-cylinder, truck, store, cup-soda,
  candy, sugarcane, leaf, factory, calendar, indian-rupee. They come with motion: a pop on the word, a keyline
  draw-in, idle loops (steam, flame, sway), a ₹ coin into the waterfall `end` icon, and a red-ring pulse on a step's
  `cue`.
  - What we saw on the tea stall: the person-stickers make the money chain human and the cards look made for the video.
    The owner picked them over line icons and duotone badges.
  - People are drawn as people. A missing sticker gets drawn in the same style before the script locks.
  - Preview: `videos/2026-12-01/tea-stall-anna/design/icon_styles.html`.
- **Length:** long 3–5 min (≈ 265–440 Telugu words: narration runs ~88 words/min, tiffin 737 words = 8:22); Short 45–60 s.
- **Payoff on screen:** every number the narration says appears as a card, tally or chart on that word
  (facts too: put "9.3 కోట్లు · సెకనుకి 3" on a `big_stat`, not only in the voice).
- **Complete sentences:** every spoken sentence has its verb. Fragments ("…131 ప్లేట్లు దాటితేనే లాభం.")
  read fine on screen but sound abrupt in the voice; Sarvam flags them.
- **Climax order:** keep one money thread together (all the app's economics), then build to the peaks
  (dine-in vs app → the coupon loss) before the month view; a what-if scene after the peak cools it.
- **Engine checks (free):** from `video-editor`, run
  `uv run python ../video-projects/.claude/skills/deveekitchen-video/chart_check.py <video>/script.md`.
  It loads the script (calc arithmetic, tally moves; no `%` in `expr`, write `× 0.05`) and test-renders every
  chart scene; it exits 1 on any error.
- **Close:** answer restated in one line + a comment question + the next video.

## 3. The visual hook: stock video for the first 10 seconds (owner rule, 2026-11-30)

Every long video opens with **about 10 seconds of real stock video** (moving footage, not stills) with
**the text overlays we already use** on top: the headline number in white, the question in the red pill,
the yellow sub-line (same look as the thumbnail and `hook:` card).

- Scene 1 is `visual: footage` with 3–4 stock **video** shots (`.mp4` from Pexels, pinned as `file:`), a cut
  about every 3 s, each shot fitting the setting (Hyderabad/South India street food, steel plates, banana
  leaf, no cutlery, no foreign signage).
- Scene 1's narration runs ≈10 s and ends on the question; each overlay line matches the spoken words.
  Use timed beats (cap 12 s, up to 4 beats, each shown from its `at` to the next):
  ```yaml
  hook:
    seconds: 10
    beats:
      - {at: 0, headline: "రోజుకి ₹12,000 వస్తుంది…", sub: "మిగిలేది ఎంత?"}
      - {at: 4, headline: "అయితే ఖర్చు?", sub: "రోజూ ఎంత పోతుంది?"}
      - {at: 7, headline: "మిగిలేది…"}
  ```
  Time each `at` to the word that says it (read the narration's word times after the voice is bought).
- No AI stills in the first 10 s: present-day, real footage only. Charts and calc cards start after it.

### Good stock video (all present-day shots)

- **Video before stills**: moving shots wherever the scene is present-day; stills only when no clip exists.
- **Readable brands/logos in stock video or photos are fine** (owner, 2026-12-01): don't reject a fitting shot for a
  shop sign, jersey, bag or QR stand; still reject watermarks, wrong setting and wrong food.
- Sources: Pexels/Pixabay (free licence, no watermark), the channel's own archive, Wikimedia Commons with
  credit. Never a watermarked preview (Shutterstock, Storyblocks, iStock comps) and never a clip ripped from
  another YouTube channel.
- Fit the setting: South Indian / Hyderabad street food, steel plates, banana leaf, Telugu signage or none;
  no cutlery, no western kitchens, no foreign text.
- One idea per shot, matched to the narration line; no shot repeats in the next scene; 3–5 s per shot.
- Pin every approved shot as `file:` and keep a contact sheet (shot vs line) in the video folder.
- **Shorts:** the same idea squeezed into the first 2–3 s: one moving stock clip of the first dish under the
  hook text, then the map or cards. In map Shorts this is its own short opening scene before the teaser,
  because card scenes allow no `hook:` panel.

## 4. Visual policy (Rev 4)

- Present day stays **real**: stock video, archive, own footage, Wikimedia Commons (credit every photo).
- **Map palette (owner pick, 2026-12-02):** `design: dk_spice_night` for every map Short and map scene (indigo
  surround, sand base fill on the featured state `{state: …, color: "#F3DDA8", cue: <first word>}`, terracotta
  `#A8452F` for extra districts without a photo, turmeric `#FFD34D` for a teaser state). Never the all-green `night_map`.
  A landlocked state needs that base fill, or its districts float in empty colour.
- AI food or people **only as illustrated, clearly non-photoreal historical scenes** in one locked style per
  video (prompt suffix in EXPLAINER_PLAYBOOK stage 7). No photoreal AI food or hands. Never AI deities, idols
  or the Tirumala temple interior.
- Label AI shots "AI చిత్రం" on screen (`ai: true`) and turn on YouTube's altered/synthetic disclosure.
- Stills: Google Flow via Claude in Chrome first (free); PoYo `nano-banana-2.1` is the paid fallback.
- **Remove visible watermarks from our own AI images** before they go in the edit (Flow/Gemini sparkle,
  any model badge): generate with spare margin and crop the corner away, or inpaint the corner with an
  image edit (PoYo `nano-banana-2.1` edit), then check the full frame at 100%. This is only for images we
  generated; the on-screen "AI చిత్రం" label and YouTube's altered-content disclosure stay on. Invisible
  provenance marks (SynthID) are left alone. Never remove a watermark from stock, news or anyone else's
  image: use a licensed, unwatermarked source instead.

## 5. Voice, music, captions

- ElevenLabs, the owner's own cloned voice: `ATYMJR0SnaN1mSrsnZEi`, `eleven_v4`, `te`,
  `narration_mode: per_scene`. Buy it only once the script and screen plan are final; report
  `character_count` before and after.
- One music bed ducked under the voice; UI sounds on (coin on tally, swoosh, hit on big numbers); no
  per-scene Freesound SFX for breakdowns. Map Shorts: a pop per card.
- **Channel watermark on every video** (owner rule 2026-12-04, all YouTube channels): a light "DeveeKitchen"
  mark (~38% white) set in from the edges (~65–75% height on the right, not the corner) so a re-uploader can't
  crop it out, off the end card (the laddu video's bottom-right mark predates this). Reference: `videos/2026-12-04/nuts-laddu/build.py`.
- **No burned captions** (long and Shorts): `captions: {mode: sidecar}`; upload the Telugu `.te.srt` to
  YouTube as CC.

## 6. Thumbnail (1280×720)

- Illustrated background from PoYo `nano-banana-2.1` (16:9, 2K): subject on the **left 55%**, the right side
  plain dark for text; prompt ends "no people, no hands, no text, no letters, no numbers, no logos".
- **Catchy question first (owner rule, 2026-12-01):** the thumbnail and the title each lead with the one
  plain question a viewer would ask, not a label or a bare number: "Restaurant or Swiggy — who makes more?" →
  "హోటల్ vs Swiggy · ఎవరికి ఎక్కువ?"; "How much does a tiffin shop really make?" → "టిఫిన్ సెంటర్ నిజంగా ·
  ఎంత సంపాదిస్తుంది?". Telugu on the thumbnail, the English version after `|` in the title. The number
  (₹351, ₹40 plate) is the yellow sub-line, not the headline. Write 3–4 options and give the owner the top 2.
- Text in HTML (Noto Sans Telugu, rendered with headless Chrome), right-aligned: the question's first half in
  white, its punch in a red `#E0283F` pill (one line, `white-space: nowrap`), the number line in yellow
  `#FFD34D`. Keep text clear of the illustration (shift the bg with `?x=`).
- Make 2 variants and let the owner pick (tiffin: the counter scene won over the plate).
- Keep the source as `thumb/thumb.html` + prompts JSON; render `thumbnail.jpg` (jpgs are gitignored).
  Template: `videos/2026-11-25/tiffin-centre-teardown/thumb/`.

## 7. Packaging (`publish.yaml`)

- Title: the same catchy question as the thumbnail, Telugu + number + emoji `|` the English question
  ("టిఫిన్ సెంటర్ నిజంగా ఎంత సంపాదిస్తుంది? ₹40 ప్లేట్ లెక్క 🧮 | How Much Does a Tiffin Shop Really Make?");
  ≤ 100 characters; Shorts end with `#shorts`. The description's first line asks it too.
- Description: Telugu claim, English claim, chapters (long), short source list, estimates note, AI voice +
  AI image disclosure, credits (Pexels; CC BY-SA photo credits with licence link; ODbL line for maps),
  comment question, hashtags `#DeveeKitchen #TeluguFood …`.
- `youtube:` `account: deveekitchen`, `kind: long|short`, `playlists:` (a list), base tags plus topic tags,
  `category: 26`, `made_for_kids: false`, `privacy: private`, `publish_at`. Validate with `social validate`.
- `pinned_comment:` the full source links; posted and pinned **by hand after the video is public**.

## 8. Upload and schedule (Studio in the owner's Chrome)

- Upload through YouTube Studio with Claude in Chrome. The extension uploads files ≤10 MB only: ask the owner
  to drag the master `.mp4` (not the `_share` copy) into the dialog and give them the absolute path.
- Checklist: title, description, thumbnail, playlist, "not made for kids", tags, language Telugu, category
  Howto & Style, **altered content: Yes**, monetisation on (mid-rolls only for videos ≥ 8 min, so not for
  3–5 min longs), ad-suitability
  questionnaire, Telugu captions published, end screen over the last 20 s (subscribe + best-for-viewer
  video; long only), visibility **Schedule**.
- **At most 2 money/economics longs a month** (owner, 2026-12-01): Dec 2026 = tiffin (6 Dec) + Swiggy biryani
  (20 Dec). Other Sundays go to other lanes (history, How It's Made) or stay empty.
- Slots (Studio audience, peak 7–8 PM IST): long-form **Sunday 18:00 IST**; Shorts **weekdays 18:30 IST**; a
  Short lead-in a few days before a long.
- Re-check Studio's copyright/ad checks before the publish date.
- After it goes public: post + pin the sources comment; for a new flagship long, set it as the channel
  trailer and the featured video for returning subscribers.

## 9. Record it

- `publish.yaml` (`video_id`, `publish_at`), `publish-log.json`, `research.md` sign-off (`verified_by`,
  `verified_on`) after the owner watches the cut end to end with sound.
- Update the channel kit's pipeline table and change log; commit in `video-projects`.

## Second QA: agy through Multi-CLI, at every stage (owner rule, 2026-11-30)

Sarvam reads the Telugu line by line; `agy` (Antigravity, Gemini) then reviews the whole thing and looks at
pictures, audio and video. **Use it at every stage's check**: research/model, script (after Sarvam, before
the owner's read), calculations, map/layout test frames, shot contact sheet, narration, captions, hook/end
card/packaging, and the final share MP4. What to send at each stage, the call and the rules:
`../video-editor/docs/EXPLAINER_PLAYBOOK.md` → "Second QA at every stage".

**Call it through Multi-CLI** (MCP server `Multi-CLI`, local service `127.0.0.1:37420`):

1. Once per session: `List-Antigravity-Models`, then a tiny read-only prompt to `Ask-Antigravity`; it must
   answer. On failure `claude mcp list | grep Multi-CLI`; on 401 `systemctl --user restart multicli` (needed
   after any `multicli service install/refresh`, which rotates the token). Never run
   `multicli service install --help`: it reinstalls instead of printing help.
2. `Ask-Antigravity`, `model: gemini-4-hydrogen-high`, `sandbox: false`, `changeMode: false`. Files by
   **absolute** `@/path`; video copied to a scratch folder first. Brief: read-only, already approved, do the
   review now, edit nothing; describe what you see first (timestamps); real problems only; JSON per
   `agy_script_schema.json` / `agy_visual_schema.json` (this folder), pasted into the prompt.
3. Verify every finding (frames, `silencedetect`, the file) and save the checked list to
   `<video>/review/agy_<stage>.md` with a CONFIRMED / wrong / not checked column.

**Every render version too (owner, 2026-12-01):** v1, v2, … and the final share copy each get their own agy pass
with the playbook's standard render brief, which always asks about **visual drift** (anything on screen early or
late against its word) and **caption drift** (SRT vs voice). **Basic issues** are fixed and re-rendered before moving
on; **improvements** (engagement, text animation, pacing) are listed for the owner, implemented only if approved.

Fallback only if Multi-CLI fails: `agy -p "<brief>" --model gemini-4-hydrogen-high --sandbox --mode plan
--output-format json --json-schema <schema.json> --print-timeout 480s`, run from the folder with the files;
for video use `--mode auto` on a scratch copy (plan mode waits for approval and times out).

Track record (2026-11-30): script 5/5 real (a spoken "నాలుగు లక్షలు" against ₹4,15,000 on screen,
"రూపాయలు" vs "రూపాయల" before a noun, GST hidden in fees, EBITDA called profit); tiffin frames: a stray divider
line at 7:55 of the scheduled cut, but a mid-video slide misjudged as the end screen; Andhra Short video via
Multi-CLI (~4 min): cards 10 and 3 late by 0.6 s / 0.4 s, a watermarked kaja photo and two caption cues
confirmed, one "silence" claim wrong (`videos/2026-11-26/district-food-map/review/`). Swiggy biryani (2026-11-30 →
12-01): shots 3 rounds (Zomato logo, selfie, same actor twice, studio bag, western boxes, ANGKAS jersey caught),
render v1 5 timing issues + tally spoilers, v2 the early Swiggy step, v3 a clipped calc label, v4 the SRT/cue
drift (+0.45 s, engine fix f47b388); wrong once (a "different voice" that measured the same). Reviews in
`videos/2026-11-30/swiggy-biryani-order/review/`.
Tea stall (2026-12-02):
- Script: 11/11 real (hook too long, a beat that spoiled the payoff, the missing leaf ratio, verbless lines, numbers
  spoken but not on screen).
- Shots: 4/4 real (a papaya seller, an empty "busy" stall, night before morning, studio cups).
- Render v1:
  - Calc rows came early, found to be an engine number-matching bug (83ef04f).
  - The waterfall drifted 2–4 s, confirmed by STT: the aligner's comma problem (83ef04f).
  - A one-frame black at a shot cut (83ef04f).
  - The full 4-min video timed out at 900 s, so send it in two halves.
- Reviews in `videos/2026-12-01/tea-stall-anna/review/`.

**On-screen language (owner, 2026-12-01):** calc rows, chart labels, tally, progress, sequence steps, sub-lines
and small tags in **English**; **Telugu** only for the hook, big_stat headlines, punchline pills/stamps and the end
card. Narration and CC stay Telugu. Cues stay on the spoken Telugu word.

**Text animations (Swiggy v11 pilot):** add `beats:` on static stretches and punchlines — tags revealing a
big_stat's facts, a counter for a striking change, the payoff number as a pill, one stamp for the twist, sequence
`focus` + `highlight` for the key numbers; `beats_overlay: true` on chart scenes when the beats sit in an empty
corner; on the toon, beats on empty space (`bottom_right`). agy ranked the counter, the focus/highlight and the
₹12 pill highest and called the stamp slightly gimmicky. Final cut at `videos/<date>/<slug>/<slug>.mp4` in
`creative_repos/video-projects` (never in `creative_bundle`; the app's file pane can't open it from a
video-editor session).

**Long-video lessons (Swiggy):** keep the tally chip off reveal scenes (it counts from the last tally and shows the
answer at the cut); cue words that are spoken once per scene; check calc rows and the end-card headline on a
full-res frame (`safe_area` misses clipping); no clean free stock for Indian UPI payment or biryani parcel boxes —
the owner accepted a branded QR stall and asked for a hand-drawn toon (`footage/s7_1_parcel_toon.html`, SVG → PNG
with headless Chrome) instead of AI; real spend is in `outputs/projects.db` `cost_lines`.

## Recipe lane: the owner's own footage (2026-12-04)

Raw phone clips of a recipe → a 3–5 min Telugu long. Reference build: `videos/2026-12-04/nuts-laddu/`
(`build.py` edit list → GPU segments → piece assembly → mix → watermark; `graphics.py` labels; `audio/make_voice.py`).
- Contact sheet first (one frame per clip, then start/end strips) and ask the owner to name what the frames
  can't show (seeds, quantities); zoom 4K frames to settle the rest.
- Beat outline (says/shows) → owner OK → spoken-Telugu narration → Sarvam + agy → owner read → voice quote.
- Voice per scene, cut at pauses, each chunk anchored to its shot (the ingredient named over that ingredient).
- Edits: punch-ins from 4K, speed ramps with 1x kitchen sound under sped-up shots, whip + step pill only at
  phase changes, English ingredient labels, Telugu title/end card, watermark, `.te.srt` sidecar.
- Thumbnail: real photo restyled with nano-banana-2.1 edit (owner liked it over the raw photo); "Protein Bomb"
  style hook for a nuts/seeds recipe.
- Render speed and traps: `../video-editor/docs/RENDERING.md` → "Raw-footage edits".

## Story lane: "90s వంటింటి కథలు" (owner, 2026-12-03)

Animated 1990s Telugu family food stories. Reference build: `videos/2026-12-03/karent-poyindi/` (3:05, from the passed
pilot `videos/2026-12-02/karent-poyindi-pilot/`). The explainer gates apply, with the number model replaced by period
facts in `research.md`.

- **Motion, nostalgia and sound over dialogue** (owner): a handful of short lines; most beats are wordless food
  close-ups and small 90s rituals, carried by many small SFX (ElevenLabs sound generation) and one music bed from the
  calm part on. No narrator except the closing line in the owner's voice.
- **Pipeline:** Flow stills (free; character sheets first, references via the ingredient picker) → **H3 on Modal** for
  speaking shots and for motion with people (silent track, "lips stay closed") → **Wan 2.2 on Modal** for object and
  scene motion → ElevenLabs voices (kids = young female voices pitched up) → `edit/assemble.py` (grade, AI label,
  `.te.srt` sidecar, −14 LUFS). The owner sets a Modal ceiling per film; re-quote before going past it.
- **Continuity checks agy caught:** no electric light while the power is off, the same hair/clothes in every shot,
  one moon, props carried into the next shot, the last two shots matching. Off-screen lines only over shots where the
  speaker's face is hidden.
- **Lip-sync prompts** ask for open eyes, a still head and closed lips in pauses, or H3 winks and mouths through gaps.
- Next episode idea: Sankranti sakinalu / ariselu (January).

## Outside reviews

The owner sometimes pastes a review from another AI. Treat it as hints: check every claim against the engine
or the model before acting (2026-11-30: its negative-bar warning was right and saved a failed paid render; its
wording ideas went through Sarvam, which rejected one of them). Say which points you applied and which not.

## Owner gates (always ask)

Script approval · topic pick · thumbnail pick · final cut watched with sound · any schedule change. Never sign
in for the owner; never enter passwords.
