# Cue-tied text animations and two QA gaps (from the Swiggy biryani video)

**Status 2026-12-01:** steps 1, 2, 3, 5 merged (13e499f); pilot (step 6) shipped as Swiggy v11 with follow-up
fixes found there: `beats_overlay` (94dba5b), headline rule vs Telugu descenders + stamp padding (15185d7), calc
card shared-column grid (08645df). Open: step 4 (strike/compare on charts); deferred bars (₹351 split, 60/28
two-row); an opt-out for the "no empty opening" rule; making the stock judge's brand rejection optional
(owner allows brands, 2026-12-01).

Owner asked on 2026-11-30 (plan reviewed by agy the same day; its fixes are folded in) for text animations that make explainers more engaging; agy (Multi-CLI) suggested 10
for the Swiggy biryani video (`video-projects/videos/2026-11-30/swiggy-biryani-order/review/agy_engagement_2026-11-30.md`).
Today only `hook:` beats can add free text to a non-map scene, and they do not fit: one fixed dark card (70% wide,
centred at 38% height), timed in seconds from scene start, ≤ 12 s. It would cover big_stat headlines, the scene 7
cartoon, and the end-screen zone. Map `callouts:` and composite `labels:` already show cue-tied text; reuse their
`{text, cue}` parsing (`declared_cue`) and `cues.resolve_cues`.

None of this adds narration (no ElevenLabs cost, no scene renumbering). Layers are per scene, so the chunk cache
re-renders only scenes that use them. Telugu text is HTML, never ffmpeg drawtext.

Tests: `.venv/bin/python -m pytest <files>` from the repo root. Lint: `.venv/bin/ruff check <files>`.
Pattern to follow: `tally_chip.py` / `calc_card.py` / `hook_card.py` (markup + extra_css returned to
`adapters/from_scene_plan.py`, wrapped in a `CompositionLayer`); script fields parsed and validated in
`packages/pipelines/src/video_editor_pipelines/explainer_script.py` into `scene["props"]`.

## 1 Opt-in ordered cue matching + repeated-cue advisory (fixes a class of bugs seen twice)
files: packages/core/src/video_editor_core/cues.py, packages/core/src/video_editor_core/typographic_scenes.py, packages/core/src/video_editor_core/composition_qa.py, tests/test_cues.py
do: Opt-in only: a scene-level `cue_order: ordered` resolves a chart's item cues in listed order (each phrase searched after the previous item's time; scene start if it did not resolve). Default stays free (first occurrence): the Swiggy scene 10 lists the 22% bar second but speaks it first, so ordered-by-default would break existing scripts. `composition_qa.cue_problems` must use the same cursor as the renderer, so an ordered cue that resolves only out of order FAILS instead of silently falling back to stagger. Add a QA advisory (not a failure) when a cue phrase occurs more than once in the scene's words, naming scene and phrase. Background: the Swiggy waterfall's "Swiggy" step fired on the first "Swiggy" 6 s early, and a sequence bullet cued "యాప్" fired on sentence 1.
done-when: `.venv/bin/python -m pytest tests/test_cues.py tests/test_typographic_scenes.py -q` passes, with tests that under `cue_order: ordered` two items whose phrases both occur twice resolve to increasing times, the default resolves the first occurrence (existing renders unchanged), an out-of-order ordered cue fails cue_problems, and a repeated phrase raises the advisory.
difficulty: medium
kind: fix

## 2 Text overflow QA gate
files: packages/core/src/video_editor_core/composition_qa.py (where `safe_area` is gathered), the HyperFrames probe it uses, tests/test_qa_overflow.py
do: Add a `text_overflow` check wired into `gather_composition_qa`. Probe each scene once, near `scene.end − 0.1 s` when every calc row / chart item has landed (calc rows start at max-height 0 with overflow hidden, so t=0 would false-fail), with that scene's sub-compositions mounted. For block/inline-block text containers compare scrollWidth/scrollHeight with client size (+1 px); for inline nowrap headlines (big_stat `span.typo-headline`) compare getBoundingClientRect() with the parent stage and the canvas. FAIL with scene id and the text. Background: the Swiggy end-card headline ran off the right edge and two calc rows wrapped and clipped, all while `safe_area` passed.
done-when: `.venv/bin/python -m pytest tests/test_qa_overflow.py tests/test_composition_qa.py -q` passes, with fixtures: a too-long nowrap big_stat headline (FAIL), a short one (PASS), a calc row whose label wraps after it lands (FAIL), an unrevealed calc row at t=0 (not probed, PASS), and the check present in gather_composition_qa output.
difficulty: medium
kind: fix

## 3 `beats:` — cue-tied text on any typographic or footage scene
files: packages/core/src/video_editor_core/text_beats.py (new), typographic_scenes.py (big_stat band), adapters/from_scene_plan.py, explainer_script.py, composition_qa.py, tests/test_text_beats.py
needs: 1, 2
do: A scene may carry `beats: [{text, sub?, cue, until?, place?, style?}]` (≤ 6). `cue` is a spoken phrase (ordered matching from step 1); a beat shows from its cue until `until` (a later phrase), the next beat in the same place, or scene end. `place`: `below_headline` (default on big_stat), `bottom_left`, `bottom_right`, `under_calc` (footage), `top_band` (end card: stays inside the top 40%). Placement must never overlap the tally chip (top-left), progress strip, calc card (top-right) or a big_stat headline. Typographic scenes are one full-canvas layer, so `below_headline` is computed inside big_stat (reserve a band under the headline/sub, or render the beats inside the big_stat markup), not from layer rects. Clamp every rect to `safe_area.safe_box` and above `content_bottom`; in a scene's last 20 s keep rects that `_end_screen_check` allows (x < width/2) and `top_band` inside the top 40%. Validate beat syntax in explainer_script.py (word times do not exist there); check spoken cues in `composition_qa.cue_problems` (FAIL) and degrade gracefully in from_scene_plan. `style`: `pill` (cream-and-ink, default), `tag` (small, several in a row), `stamp` (ink-red, slight tilt, short pop), `counter` (`text: "₹2 → ₹17.58"` steps the number). HyperFrames drops child opacity animations inside an opacity-animated parent (see notes in hook_card.py / calc_card.py / progress_strip.py): animate the container's transform/opacity only and step counter digits with visibility keyframes, as calc_card does. Motion is calm: fade + 8 px rise, 0.35 s; no bounce. A `stamp` beat also covers the scene 12 "నష్టం" stamp without step 4.
done-when: `.venv/bin/python -m pytest tests/test_text_beats.py tests/test_adapter_scene_plan.py tests/test_composition_qa.py -q` passes, with tests for timing from cues, `until`, per-place rects inside safe_box/content_bottom that do not intersect the tally/calc/headline rects at 1920×1080 and 1080×1920, the `top_band` and end-screen limits, a counter with no nested opacity animation, malformed beats rejected by explainer_script, and an unspoken cue failing cue_problems.
difficulty: hard
kind: change

## 4 Emphasis on chart elements: strike, stamp, compare bracket (second wave — cut first if time is short)
files: typographic_scenes.py (waterfall, bar_compare, and their isometric `_waterfall_iso` / `_bar_compare_iso` paths), composition_qa.py, tests/test_chart_emphasis.py
needs: 1, 3
do: On waterfall `start`/`steps`/`end` and bar_compare `bars`, accept `strike: <phrase>` (an ink-red line sweeps across that element's value label on the phrase) and `stamp: {text, cue}` (a small `stamp` beside the element). A chart may carry `compare: [{a: <label>, b: <label>, text, cue}]`: on the cue, dim the other elements to 40% and draw a hairline bracket between a and b with `text` above it (e.g. "₹24 < ₹50"); the next compare entry moves the bracket. Cover both flat and isometric (`style: isometric/extruded`) renderers: draw brackets/strikes in one shared overlay SVG above the `_IsoFrame` bar tops so a bracket between non-adjacent steps clears taller bars in between. Dim with a property that does not fight `tp_entry_*` / `tp_isofade_*` opacity animations (e.g. `filter: opacity(0.4)` on a wrapper). Export strike/stamp/compare cues through `scene_cues` so cue_problems checks them, without shifting `item_N` delay indexing. Existing charts without these keys render byte-identically.
done-when: `.venv/bin/python -m pytest tests/test_chart_emphasis.py tests/test_typographic_scenes.py -q` passes, with tests that strike/stamp/compare emit markup with the cue delay in flat and isometric charts, unknown labels in `compare` are rejected, cue_problems sees their cues, and a chart without the keys renders unchanged.
difficulty: hard
kind: change

## 5 Sequence focus and highlights
files: typographic_scenes.py (`_sequence`, CSS near the `.typo-step` rules), tests/test_sequence_focus.py, tests/test_typographic_scenes.py
needs: 1
do: `focus: true` on a sequence dims earlier items when a later one lands, using a property that does not fight the `.typo-step` `tp_entry_*` opacity animation (e.g. `color`/`filter` on an inner wrapper; no nested opacity). A step may carry `highlight: [<substring>, ...]` (underline sweep when the step lands; optional, cut first). Shorten the vertical connector so it never hangs above item 1, and update `test_sequence_renders_steps_and_a_connector` accordingly.
done-when: `.venv/bin/python -m pytest tests/test_sequence_focus.py tests/test_typographic_scenes.py -q` passes, with tests that with `focus: true` item k is dimmed from item k+1's cue time, without `focus` nothing is dimmed, highlight substrings get the sweep markup, and the connector starts below item 1.
difficulty: medium
kind: change

## 6 Pilot on the Swiggy video, docs
needs: 2, 3, 5 (and 4 if done)
do: Add the agy suggestions to `video-projects/.../swiggy-biryani-order/script.md` (scene 2 sub-line beats, scene 7 cost pills, scene 9 "₹63 లోపే" tags then "≈ ₹12 మాత్రమే", scene 2 "₹40 కూపన్ · చివర్లో" pill, scene 4 "₹2 → ₹17.58" counter, scene 8 compare brackets on "రైడర్ కంటే తక్కువ" / "ప్రభుత్వం కంటే తక్కువ", scene 12 "నష్టం" stamp beat (+ strike on "₹24 కాదు" if step 4 is done), scene 13 focus + highlight "60%"/"28%", scene 14 "అంచనా" stamp + "తర్వాత: తెలంగాణ ఫుడ్" in the top band). Re-render on the same job id ($0: no narration change), frame-check, agy review via Multi-CLI. Document the keys in `docs/STOCK_EXPLAINERS.md` and `docs/EXPLAINER_PLAYBOOK.md` stage 6.
Deferred (no step yet): agy's "₹351 split into 6 blocks" bar (scene 9), the "60% orders vs 28% profit" two-row bar (scene 13) and the ₹24 → −₹5 counter on the waterfall end.
done-when: on the Swiggy build every composition QA check passes except the owner-accepted `duration` (cues and text_overflow included), a frame check at each new beat's cue time shows it landing with its word and clear of tally/calc/headline/end-screen zones, and an agy review (Multi-CLI) of the share copy finds no new high-severity issue.
difficulty: medium
kind: change

## Order and scope (agy's "cut first")

Ship first: 1 (opt-in ordered cues), 2 (text_overflow), 3 (beats: pill/tag/stamp/counter), 5 (focus + connector).
That covers 8 of the 10 suggestions. Then 4 (strike/stamp/compare on flat + isometric charts) if wanted.
