---
name: video-editor
description: >
  Use when building, reviewing or debugging a video in this repository:
  `ve short`, `ve explain`, `ve musical`, the QA gates, cost approval, the
  `videos/<date>/<project>/` layout, or a parity/regression check.
---

# Video editor build loop

One Composition IR, one compiler, one HyperFrames render. A change to a
template, caption, transition or effect belongs in the IR or the compiler, not
in a per-project script.

Drama episodes (script → voices → stills → animatic → clips → cut → promo → dubs) live in the sibling repo
`../drama-studio` (skill `drama-episode`, playbook `docs/DRAMA_PRODUCTION_PLAYBOOK.md` there). Video scripts
and short packs live in `../video-projects`, reached here through the `videos` and `shorts` symlinks.

Editing the user's own phone-recorded talking-head clips (stitch, 9:16 → 16:9, voice cleanup, trim to a
time limit from a transcript): skill `phone-vlog-edit`.

Coding/tech tutorials with the user's talking cartoon avatar over real screen captures (Python Decoder channel):
skill `tech-tutorial-video`, recipe `docs/TECH_TUTORIALS.md`.

Trying an outside repo, skill pack or model before adopting it: do it in `../tool-lab` (skill `tool-trial`,
`REGISTRY.md` first); adopted pieces are ported here with tests.

## Commands

```bash
ve short <pack>/short.yaml          # content pack -> stills/voice/align/render/QA
ve explain <script.md>              # script or --from-topic -> explainer
ve musical --music <file> --media-dir <dir> --lyrics <file> --output <mp4>
ve run <source> --job-id <id>       # v2 raw-footage pipeline
ve footage-edit <edit.yaml>         # own phone clips + narration -> recipe/vlog (docs/RENDERING.md)
ve doctor                           # ffmpeg filters, HyperFrames, Chrome, agy
```

Every render writes under `projects/<job>/` (work) and `outputs/<job>/`
(final). Once QA passes, copy `outputs/<job>/final.mp4` to
`videos/<date>/<slug>/<slug>.mp4`, the delivery copy (gitignored). The queue DB follows
the output root.

**Rendering** (`docs/RENDERING.md`):
- **NVIDIA profile:** automatic. NVENC encodes, PRIME offload keeps Chrome on the RTX 3050 and off the AMD
  iGPU, with 6 workers. `VE_RENDER_GPU=0` turns it off.
- **Captions:** burned as a transparent overlay; Telugu never falls back to drawtext.
- **Long renders:** run them detached with `setsid systemd-run --user --scope -p MemoryMax=20G`.
- **Re-runs:** the same `--job-id` with unchanged narration reuses cached voice at no ElevenLabs cost. The key
  includes the scene's position, so inserting or splitting a scene can re-buy every later scene. Check
  `character_count` before and after.

## Explainer features to reach for

- **Follow `docs/EXPLAINER_PLAYBOOK.md` stage by stage** for any numbers-led explainer: number model before
  the script, voice bought only after the script and screen plan are final, every chart element on a spoken
  cue, approved shots pinned as `file:`, hook as an overlay (never a new scene), end card `align: top`,
  and every outside-review claim checked on frames before fixing.
- **IMPORTANT (owner rule, 2026-12-02): every explainer uses `icon_style: sticker`.** These are full-colour sticker icons
  with motion: a pop on the word, a keyline draw-in, idle loops (steam, flame, sway), a ₹ coin drop into the waterfall
  `end`, and a red-ring pulse on a step's cue. Put an icon on every cost and actor (calc, ledger, waterfall, bars,
  big_stat). People are drawn as people (`farmer`, `helper`, `plucker`). When a sticker is missing, draw it in the
  same style before the script locks. Why and how: playbook top section.

- **Business breakdowns** (`docs/STOCK_EXPLAINERS.md`):
  - `visual: footage` gives a vision-checked stock clip with an AI-still fallback. `shots:` cuts a scene into
    several stock clips, photos or own files (`query:`, `photo:`, `file:`; `ai: true` labels a file). No stock
    clip repeats in a video.
  - The automatic AI-still chain is `poyo_ai → openrouter → fal_ai`. For free Flow stills, drive Flow
    through Claude in Chrome and use them as `file:` shots.
  - A `tally` chip keeps a running cash box.
  - `calc` cards are arithmetic-checked, and the tally must move by their cash rows. A row lands on its spoken
    amount ("₹4.20", "75 పైసలు"). Add `cue:` when the narration rounds the number.
  - `layout: ledger` closes the day.
- **Isometric charts** (`docs/templates.md`; trial `../tool-lab/trials/2026-11-30-isometric-explainer/`):
  `layout: waffle`, `bar_compare` `style: extruded|stacked` (`slab:`, `reference:`), `waterfall`
  `style: isometric`. Seekable CSS. They sit in the left half beside a calc card. On 16:9 they are small
  (about square). A cross-scene board with camera pans is not built (stage 2).
- **Map-story reels** (`docs/MAP_STORIES.md`):
  - `frame: full` plus `design: night_map`.
  - `journey` (km counter, travelling icon, `follow`, `along: <river>`, `shape: heart`).
  - `state:`/`district:` regions, filled or photo-masked, with
    `image_prompt`/`image_query` photos fetched by the pipeline.
  - `bubbles` and `stickers`.
  - `cards` (large photo + title + `badge` popping in on each cue, with a pop sound) and per-item `zooms`; card
    scenes fit the map below the card. Full recipe for 9:16 district-listicle Shorts: `docs/MAP_SHORTS.md`.
  - Local `image:` paths resolve from the `video-editor` cwd (`videos/<date>/<slug>/photos/x.jpg`), and
    region photos must be cropped tight to the subject.
- **Shorts without burned captions:** front matter `captions: {mode: sidecar}` skips the burn and writes
  `final.srt` (`ve explain` and `ve short`).
- **Re-render on the same `-j` job id** after edits: narration and music are reused; a new id buys them again.
- **Indian-language lines get a Sarvam second read before the voice is bought** (Telugu, Tamil, Hindi…):
  `../drama-studio/scripts/dialogue_check.py` for drama `shots.json`; `scripts/narration_check.py <script.md>`
  for explainer narration (see `docs/EXPLAINER_PLAYBOOK.md` stage 2). Flags are hints, the owner's read is the gate.
- **Second QA at every stage: agy through Multi-CLI** (`Ask-Antigravity`, `gemini-4-hydrogen-high`): research,
  script (after Sarvam), calcs, test frames, shots, voice, captions, packaging and the final share MP4.
  Absolute `@/paths`, "read-only, already approved", describe-first, JSON verdict; verify every finding;
  save to `<video>/review/agy_<stage>.md`. Stage table and fallback: `docs/EXPLAINER_PLAYBOOK.md`.
  **Every render version gets its own agy pass** (standard brief in the playbook: always asks visual + caption
  drift vs the voice). Fix basic issues before moving on; list improvements for the owner to decide.
  Readable brands in stock video/photos are fine (owner, 2026-12-01); watermarks are not.
- **Text animations:** scene `beats:` (pill/tag/stamp/counter on a spoken cue), sequence `focus:` +
  `highlight:`, opt-in `cue_order: ordered`; `beats_overlay: true` keeps a chart full size when beats sit in
  empty space. Docs `docs/STOCK_EXPLAINERS.md` → Cue-tied text beats; lessons in the playbook stages 5 and 12.
- **On-screen language (DeveeKitchen):** labels, calc rows, tally, tags in English; Telugu only for the hook,
  headlines, punchline pills/stamps and end card. Quote YAML labels that contain commas.
- **Tally/cue/spend pitfalls:** tally chip counts from the last scene with a tally (keep it off reveal scenes);
  a cue word spoken twice fires on the first (cue a unique word); `safe_area` misses clipped text (check calc rows
  and end card on a full-res frame); real spend = `outputs/projects.db` `cost_lines`, not the QA cost line.
- **Telugu and other non-Latin narration:**
  - Use `narration_mode: per_scene`; Whisper skips synthetic Telugu.
  - Spell numbers for the voice with `pronunciations`.
  - Write map cues in the narration's script.
  - The ElevenLabs Telugu voice runs about 25% slower than Sarvam's.
- **Before a paid run:** read the estimate gate's table (`echo n | ve explain ...`
  prints it and spends nothing). Quote it again if a change raises the price,
  for example switching to per-scene Sarvam narration.
- **Credits in descriptions:**
  - District shapes need the ODbL line.
  - Disclose AI-generated images.

## Gates (fail closed)

- **Cost:** every paid request is priced from `pricing.yaml`; a run without an
  approval file refuses to spend. Do not bypass the gate in a script.
- **Composition:** `hyperframes check` (lint, runtime, layout, contrast) plus a
  snapshot at each scene midpoint; a blank frame fails.
- **Measured file:** duration, loudness (-14 LUFS, -1 dBTP), true peak, caption
  coverage, silent gaps, tail. The check reads the shipped file, not the plan.
- **Parity:** `uv run python scripts/parity_rebuild.py` (scene-plan,
  render-graph, musical). Never change a threshold to make a case pass; fix the
  primitive default or the adapter mapping.

## Rules

- Times are absolute seconds, quantised to the frame grid.
- Scene windows are contiguous and cover the composition duration.
- Media layers are root-level clips; never nest them.
- No JS-dependent motion; every effect must survive a deterministic frame seek.
- No test makes a network call or spends money; providers are faked.
- Inside Claude Code's sandbox `uv run` fails on snap-confine: use `.venv/bin/python -m pytest <files>`
  and `.venv/bin/ruff`.
- `uv run pytest -n 8 -m "not integration and not slow"`, `uv run ruff format
  --check .`, `uv run ruff check .`, `uv run mypy apps packages`, `uv run
  lint-imports` before a commit.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| FFmpeg filter rejected | `ve doctor`; FFmpeg 6.1+ static validation rejects runtime variables in `zoompan` `x`/`y` |
| Render freezes at t=0 | root `data-no-timeline`; CSS-only motion |
| Text falls back | the family must be in `BUNDLED_FONTS`; Devanagari, Korean and Telugu are bundled |
| Telugu letters detached, no conjuncts | text went through FFmpeg drawtext (no shaping); captions must come from the HyperFrames overlay (`overlay_burn`), PIL text needs `Layout.RAQM` and Noto Sans Telugu |
| Render very slow or AMD in the log | `gpu_render_profile()` env missing on that HyperFrames call; check `nvidia-smi` shows Chrome during the render |
| `agy` 429 | account `generate_image` quota; re-run `VE_AGY_INTEGRATION=1 uv run pytest -m integration tests/test_agy_image_integration.py` |
| Parity SSIM miss | compare the primitive/adapter output at the failing frame; do not lower the threshold |

## Planning

- Open work: `docs/ISSUES_BUGS.md`.
- Forward plan: `docs/archive/plans/ROADMAP_2026-10-28.md`.
- Executable slices: `docs/archive/plans/2026-10-28-roadmap-execution.md`.

Optional plugins: `huggingface-skills` (model downloads/VRAM for 2.5D),
`mcp-server-dev`, `ffmpeg-llm`, `image-generation`. Disable unrelated servers
(Vercel, Expo, Supabase, data-engineering) per session to cut context; that
list is machine-local and not committed.
