# Isometric charts (stage 1): waffle, extruded/stacked bars, isometric waterfall

Stage 1 of the isometric look trialled in
`/mnt/data2/git_repos/creative_repos/tool-lab/trials/2026-11-30-isometric-explainer/` (README there; the
CSS-only reference implementation is `css_variant/gen.py`, the look is `isometric-proof.mp4` /
`proof/index.html`). First user: the DeveeKitchen tiffin teardown
(`../video-projects/videos/2026-11-25/tiffin-centre-teardown/script.md`, 16:9, design `cream_editorial`).
Everything stays inside the existing per-scene typographic model in
`packages/core/src/video_editor_core/typographic_scenes.py`: pure layout functions returning `_Item`s with
cues, dispatched by `_LAYOUTS`, delays resolved by `render_typographic`, chart items carry `typo-chart` so
their children read the item's delay from `--d`. Seekable CSS only (no JavaScript, no GSAP): the root page
has `data-no-timeline`. Bar growth is CSS `@keyframes` on `d: path(...)` between two paths with the same
command structure (proven in the trial). Bad props raise `SceneRenderError`; script-level checks go in
`packages/pipelines/src/video_editor_pipelines/explainer_script.py`. Labels are HTML (escaped, Telugu must
shape), never SVG `<text>`, positioned in percent of the chart box. Run tests with
`.venv/bin/python -m pytest <file> -q`.

Isometric projection (world units, z up): `sx = (x − y)·cos30°`, `sy = (x + y)·0.5 − z`. A box with
footprint (x, y, w, d) from z0 to z0+h shows three faces: left = the +y face
`(x,y+d,z0) (x+w,y+d,z0) (x+w,y+d,z1) (x,y+d,z1)`, right = the +x face
`(x+w,y,z0) (x+w,y+d,z0) (x+w,y+d,z1) (x+w,y,z1)`, top = `(x,y,z1) (x+w,y,z1) (x+w,y+d,z1) (x,y+d,z1)`.
Draw back to front (smaller x+y first). Look: white/paper tops, faces slightly darker tints, thin
line-art strokes; the board is two stacked thin slabs (double outline), as in the trial.

## 1 I1 Isometric SVG kit
files: packages/core/src/video_editor_core/iso_svg.py, tests/test_iso_svg.py
do: A small pure module with: `project(x, y, z)`; `box_faces(x, y, w, d, z0, h)` returning the three face paths as `"M a,b L c,d L e,f L g,h Z"` strings (3 decimals, always exactly four points, so any two heights interpolate under CSS `d: path()`); an `IsoTone` (top, left, right, stroke hex) built by `tone(base_hex, paper_hex)` that mixes the base toward the paper colour for the faces (top lightest, right darkest) and darkens the base for the stroke; `board(x, y, w, d)` returning the SVG markup of the two-slab board; a bounds helper that collects projected points and returns an SVG `viewBox` with a margin plus its aspect ratio; `grow_css(name, lo_faces, hi_faces, duration, delay_expr)` returning `@keyframes` + rules that animate each face's `d` from the low to the high path with `animation-fill-mode: both` and a delay expression such as `var(--d, 0s)`; and a `depth_key` for back-to-front sorting. Tests cover the projection numbers, identical command structure across heights, tone ordering, viewBox bounds and deterministic output.
done-when: `.venv/bin/python -m pytest tests/test_iso_svg.py -q`
difficulty: medium

## 2 I2 Waffle layout
files: packages/core/src/video_editor_core/typographic_scenes.py, packages/pipelines/src/video_editor_pipelines/explainer_script.py, tests/test_typographic_scenes.py, tests/test_explainer_script.py, docs/templates.md
do: `layout: waffle` with `value` (required, finite, 0–100; filled tiles = round(value)), optional `headline` (default `"{value:g}%"`, counted up with the existing count markup), `label` (text beside the number, e.g. "of every ₹100 stays"), `cue` (phrase that starts the fill; default none = with the scene opening), `color: ink|accent` (filled tiles, default ink) and `style: isometric|flat` (default isometric). One `typo-chart` item holds the headline above the grid and the 10×10 grid (no overlap, everything inside the chart box, chart box aspect taken from the iso viewBox); it is the layout's opening. Isometric: 100 white tiles on the board (iso kit), the filled tiles as taller dark boxes dropping in back to front (row+col order) with a staggered delay so the whole fill takes the same time as the count-up (`COUNT_SECONDS`) and the number and the tiles land together. Flat: a square 10×10 grid with the same fill order and timing. Validate `value` and `style` in `explainer_script.py` (a script with value 120 or style `cube` fails to parse with a clear message). Document in docs/templates.md with an example (`value: 31`, label "₹100 అమ్మకంలో మిగిలేది").
done-when: `.venv/bin/python -m pytest tests/test_typographic_scenes.py tests/test_explainer_script.py -q`
needs: 1
difficulty: medium

## 3 I3 Extruded and stacked bar_compare
files: packages/core/src/video_editor_core/typographic_scenes.py, packages/pipelines/src/video_editor_pipelines/explainer_script.py, tests/test_typographic_scenes.py, tests/test_explainer_script.py, docs/templates.md
do: `bar_compare` takes `style: flat|extruded|stacked` (default flat = today's bars, unchanged output). Extruded: the same 2–4 bars stand as isometric columns in a row on a board (iso kit), height proportional to value with the tallest at a fixed world height (keep true proportions; a bar under 2% of the tallest gets a thin visible minimum and nothing else changes), each column grows with `d: path()` keyframes from its item's cue (`--d`), its formatted value (existing `unit`/`{v}` rules) appearing above its top as it lands and its label (with optional icon) under its front; the largest bar in the accent tone, others in the muted tone, per-bar `color: accent|muted|ink|negative` overrides. Optional `reference: {value, label}` draws a dashed line at that height across all columns with its label, shown from the scene start. Stacked: same columns built from slabs of `slab: <value per slab>` (required for stacked, positive; at most 60 slabs per bar; a final partial slab for the remainder) that drop in one after another, the stack's run taking about the same time as an extruded grow. The board is an uncued scaffold item shown from the start; one item per bar keeps today's cue semantics (default cue = label, `cue: false`). Validate `style`, `slab` and `reference` in `explainer_script.py`. Document both styles with examples (gas ₹40/day vs plate ₹300/day; monthly ₹1.13 L as 30 day-slabs of ₹3,764).
done-when: `.venv/bin/python -m pytest tests/test_typographic_scenes.py tests/test_explainer_script.py -q`
needs: 2
difficulty: hard

## 4 I4 Isometric waterfall
files: packages/core/src/video_editor_core/typographic_scenes.py, packages/pipelines/src/video_editor_pipelines/explainer_script.py, tests/test_typographic_scenes.py, tests/test_explainer_script.py, docs/templates.md
do: `waterfall` takes `style: flat|isometric` (default flat = today's output unchanged). Isometric keeps the same props, checks and cue timing: each span becomes a column on a board along x, from z = the lower level to the higher (same vertical scale for all), totals in the accent tone, negative steps in the negative colour's tone, positive steps muted; a step column grows from the level it continues from (a negative step grows downward from the running level, a total upward from the board) with `d: path()` keyframes on its cue, with a thin dashed connector at each level between neighbouring columns and the existing signed, Indian-grouped value above and label below each column. Levels below zero cannot stand on the board: an isometric waterfall whose running total goes negative raises `SceneRenderError` (and fails the script parse) with a message suggesting `style: flat`. Document with the tiffin example (₹12,000 → ₹3,764).
done-when: `.venv/bin/python -m pytest tests/test_typographic_scenes.py tests/test_explainer_script.py -q`
needs: 3
difficulty: medium
