# Rendering: speed, the NVIDIA card, captions, where files go

How a `ve explain` render runs on this machine and what makes it fast or slow. Measured on the DeveeKitchen
tiffin video (9:20, 22 scenes, 35 stock shots), 2026-11-25.

## Passes and their cost

| Pass | What it does | Time (9:20 video) |
|---|---|---|
| Footage | Stock search, download, vision judge per shot; AI fallback stills | 10–30 min (the long pole) |
| Scene render | HyperFrames: one Chrome per worker, frames streamed to one encoder | ~5 min |
| Audio mix | Narration, music bed, SFX | seconds |
| Caption burn | Transparent caption page → RGBA PNGs → FFmpeg overlay | ~9 min cold (0.9 s per video second); 79 s with the chunk cache warm |
| QA | Gates, `hyperframes check`, frame snapshots | 1–3 min |

A full re-run with cached narration, music and stock is about 20–40 min. The narration cache key is the
narration text plus the scene's id (`narration_scene_N`, its position in the script), so a re-run with the
same `--job-id` and unchanged narration costs no ElevenLabs characters. Inserting or removing a scene shifts
the ids of every later scene and can re-buy their narration.
Check the account's `character_count` before and after a render.

## Raw-footage edits (own camera clips): GPU path, measured 2026-12-04

For videos cut from the owner's own phone footage (first one: the nuts & dry fruits laddu recipe,
`../video-projects/videos/2026-12-04/nuts-laddu/build.py`, 39 Pixel 4K HEVC clips → 3:51 at 1080p). Not `ve explain`.
This path is now the `ve footage-edit` command; see "Raw-footage edits: `ve footage-edit`" below.

| Stage | First version (CPU) | GPU version |
|---|---|---|
| Segments (46 shots: trim, speed, zoom, grade) | ~5–6 min, `zoompan` + libx264 at ~10 cores per shot | 197 s, 4 in parallel |
| Assembly (transitions + labels) | 13–14 min, one 46-input `xfade` graph with 30 full-frame looped PNGs, 14 GB RAM, swapping | 31 s |
| Mux (watermark + audio) | ~1 min | 43 s |

What made it fast:
- **Segments on the GPU:** `-init_hw_device vulkan -hwaccel cuda` decode, then `libplacebo` with per-frame
  `crop_w/crop_h/crop_x/crop_y` expressions (`t` in seconds) for push/pull/punch zooms from the 4K frame, plus
  `contrast/saturation/gamma` for the grade, then `h264_nvenc`. One 8 s punch shot: 15.4 s CPU → 5.5 s GPU at
  under one core. The 4 GB laptop RTX 3050 runs 4 at once; VRAM is not the limit.
- **Overlays burned into each segment** from their absolute timeline windows, not layered over the whole video.
- **Frame-exact timeline:** every segment a whole number of frames, every transition whole frames.
- **Assembly from pieces:** each segment's body and each transition (an `xfade` of the outgoing tail and the
  incoming head) is encoded with the same NVENC settings, then stream-copy concat.

Traps:
- A long `xfade` chain silently ends early unless every input gets `settb=AVTB,setpts=PTS-STARTPTS,fps=30`.
- A segment whose source runs out (out point past the clip end) comes out short and shifts every later
  transition; pad with `tpad=stop_mode=clone`.
- Noto Sans Telugu has no Latin glyphs: draw mixed Telugu/English text as separate runs (PIL + raqm).
- Still on the CPU: photo Ken Burns (`zoompan`) and the blurred end card at 4K, the slowest remaining parts.

## The NVIDIA profile (automatic)

`video_editor_core.hyperframes_cli.gpu_render_profile()` adds settings to every HyperFrames call (render,
check, snapshot):

- **Flags:** `--gpu --browser-gpu --workers 6`. NVENC encodes, and Chrome renders WebGL and raster on the GPU.
- **Environment:** PRIME render offload (`__NV_PRIME_RENDER_OFFLOAD=1`, `__GLX_VENDOR_LIBRARY_NAME=nvidia`,
  `__VK_LAYER_NV_optimus=NVIDIA_only`). Without it Chrome picks the AMD Radeon 680M iGPU even with `--gpu`.
  The HyperFrames log shows the renderer it picked (`browserGpuMode probe → ... NVIDIA GeForce RTX 3050`).
- **Switches:** it is on when `nvidia-smi -L` finds a GPU. `VE_RENDER_GPU=0` turns it off and `=1` forces it
  on. `VE_RENDER_WORKERS=N` overrides the worker count.
- **VRAM** (RTX 3050 Laptop, 4 GB, 3 GB budget): 6 workers use about 2.2 GB, 10 workers about 3.3 GB.
  Keep the default of 6.
- **Gain:** on a 30 s benchmark the GPU did not speed up frame capture (Chrome BeginFrame stays CPU-bound,
  about 1× realtime per job). It moves encoding off the 16 CPU threads, and with 6 workers the 9:20 scene
  pass takes about 5 min.

Modal and RunPod would not help: the work is Chrome frame capture, not GPU compute.

## Captions: transparent overlay, never drawtext for Telugu

The old caption pass loaded the whole 600 MB composed video into Chrome as a `<video>`. Chrome decoded it
frame by frame on the CPU, took 112 min, hit the HyperFrames timeout, and `render_graph` silently fell back
to FFmpeg `drawtext`. drawtext cannot shape Telugu, so vowel signs came out detached and conjuncts never
formed.

`video_editor_core.overlay_burn.burn_overlays` (used by `burn_captions`) works like this:

1. It renders only the caption layers on a transparent page (`overlay_only`, no base video) as a PNG
   sequence. The page is split into chunks of about 30 s (`OVERLAY_CHUNK_SECONDS`), cut between caption
   lines, because Chrome's cost grows with the number of clips on the page.
2. Chunks with no caption are hard links to one blank PNG.
3. FFmpeg overlays frame N on frame N of `mixed.mp4`, encodes with `h264_nvenc` (falling back to `libx264`),
   and copies the audio.
4. If the HyperFrames caption render fails, captions that need shaping (`shaped_text.needs_shaping`) raise
   `ComplexScriptRenderError` instead of falling back. Latin captions may still use the FFmpeg path.

To check a Telugu render, crop the caption band and look for a formed conjunct (for example క్యూ).

## AI labels and images

- **Label:** `ai_label.label_ai_stills` draws the script's `ai_label` pill on every AI still: any image from
  `poyo_ai`, `openrouter`, `fal_ai`, `replicate_image`, `flow_image` or `agy_image`, and any `file:` shot
  marked `ai: true`. Telugu text is drawn with Noto Sans Telugu and raqm shaping; Latin uses Inter.
- **Image chain:** `assets.image_chain` is `[poyo_ai, openrouter, fal_ai]`.
  - `agy_image` stalled without writing a file.
  - `flow_image` (flow-mcp) times out since Flow renamed its agent toggle. Each still lost about 2 min
    before PoYo answered.
  - Both stay available by name (`--image-provider`). Free Flow stills come from Claude driving Flow in the
    user's Chrome (STOCK_EXPLAINERS.md, "Flow stills through Claude in Chrome").

## Running a long render

- Run it detached with a memory cap, so it outlives the session and cannot exhaust RAM:

  ```bash
  setsid systemd-run --user --scope -p MemoryMax=20G --unit=<job>-$(date +%s) \
    .venv/bin/ve explain <script.md> --job-id <job> --music-path <bed.mp3> -y > <log> 2>&1 < /dev/null & disown
  ```

  Stop it with `systemctl --user stop <unit>.scope`; that stops Chrome and FFmpeg too.
- The log shows warnings only. Progress shows in file times under `projects/<job>/`: `rendered.mp4`, then
  `mixed.mp4`, then the caption PNGs, then `outputs/<job>/final.mp4`.
- **Where the finished file goes.** `ve explain` writes `/mnt/data2/video-editor-data/outputs/<job>/final.mp4`.
  Once QA passes, copy it into the video's folder in video-projects as
  `videos/<date>/<slug>/<slug>.mp4`. `*.mp4` is gitignored there. Keep older cuts in the outputs folder under
  names that say what was wrong with them (for example `final_v3_badcaptions.mp4`).
- **Tests:** use `.venv/bin/python -m pytest <files>`. Inside Claude Code's sandbox, `uv run` fails on
  `snap-confine`.

## Chunked render cache (on by default)

The scene pass renders in chunks of whole scenes (about 45 s each), and each chunk is cached by a hash of its
compiled project. A re-run renders only the chunks whose scenes changed, then joins them by stream copy and
mixes the audio once. Design and research: `plans/2026-11-25-chunked-render-concept.md`. Plan:
`plans/2026-11-25-chunked-render.md`.

- **Switch:** `VE_RENDER_CHUNKS=0` falls back to the single HyperFrames pass. The cache lives in
  `projects/<job>/render_cache/` (`manifest.json` plus `<hash>.mp4`); each run prunes hashes it did not use.
  `projects/<job>/chunked/chunked_render.json` reports which chunks were rendered or reused.
- **Workers:** `VE_RENDER_WORKERS=8` stays within a 3 GB VRAM budget on the 4 GB RTX 3050 (6 workers ≈ 2.2 GB,
  10 ≈ 3.3 GB). Chunks render one after another, so VRAM never stacks.
- **Parity with the single pass** (tiffin, 9:20, 2026-11-26): the joined video has exactly the planned frame
  count (16,814; the single pass rounds up to 16,815). Average PSNR 37.7 dB. The few low-PSNR frames are
  shot or scene cuts landing one frame (33 ms) apart, which no one can see. Loudness matched after the cue
  mix stopped losing 3 dB on mono narration.
- **Measured on the tiffin video, full `ve explain` with cached narration and footage:**

  | Run | Chunks rendered | Wall time |
  |---|---|---|
  | Cold (every scene changed by the timing fixes) | 10 of 10 | 19:04 |
  | Three scenes changed (4, 10–12, 21–22) | 3 of 10 (≈ 68 s of rendering) | 13:33 |
  | One scene changed (scene 22 text) | 1 of 10 | 12:53 |

  The scene pass is no longer the long pole.

## Caption chunk cache (on by default)

Each non-blank ~30 s caption chunk (`overlay_burn`) is keyed by its compiled, rebased HyperFrames project plus
width, height, fps, the HyperFrames version and an `overlay-png-v1` tag, so keys never collide with scene-chunk
keys. Entries live in `projects/<job>/overlay_cache/<key>/` (PNG frames) with `manifest.json`. A hit needs the
exact PNG count and is hard-linked in; a miss renders, checks the count, then stores. Unused keys are pruned
after a successful run. `VE_OVERLAY_CACHE=0` turns it off.

Because a chunk is rebased to t=0, unchanged captions still hit when an earlier scene's length changes, as long
as the chunk cuts fall at the same caption lines. A narration edit that reflows the lines misses only the
chunks it touches.

**Measured on the tiffin video (8:16), 2026-11-26, identical re-run with every cache warm:** 10:38 wall time,
0 of 9 scene chunks and no caption chunk rendered, picture byte-identical (video MD5) to the run that filled the
caches. Scene join about 18 s, music mix 14 s, caption burn 79 s (was about 9 min). What is left is the
footage pass before the render (about 8 min: the vision judge and asset checks re-run because their verdicts are
not cached) and QA after it. Caching the footage verdicts is the next step.
- **Keeping approved footage:** the stock cache key includes a duration estimated from the narration's word
  count, so editing display text (for example words → digits) re-runs stock search for that scene. To keep
  approved shots, pin them as `file:` shots (see STOCK_EXPLAINERS.md). That is how the tiffin edits kept
  every shot.

## HyperFrames version: 0.9.7 (from 2026-12-02)

`package.json` pins `hyperframes` **0.9.7** (was 0.8.208). `ve doctor` shows `0.9.7  local bin, pinned 0.9.7`.
The render flags `ve` passes (`--gpu --browser-gpu --workers N --frames-cache-dir`) are unchanged. No release
from 0.8.208 to 0.10.10 lists a breaking change to them. 0.10.0 raises the floor to Node 22.19 (we run 22.22).

**Regression, 2026-12-02.** Four scenes from tool-lab's sprite-engine set (`regress.json`) were copied and
rendered with each version. Same flags (`--gpu --browser-gpu --workers 6`), PRIME env set, telemetry off.
Per-frame SSIM comes from ffmpeg `ssim` against the 0.8.208 render. The bar: mean ≥ 0.999, no frame < 0.99, and the
same frame count.

| Scene | Footage clips | Frames | 0.9.7 vs 0.8.208 | 0.10.10 vs 0.8.208 | 0.8.208 vs itself | Wall s: 0.8.208 / 0.9.7 / 0.10.10 |
|---|---|---|---|---|---|---|
| swiggy4 | 0 | 1,486 (all three) | mean 1.00000, min 1.0000 (bit-exact) | mean 0.99993, min 0.9998 | — | 18.3 / 18.7 / 17.9 |
| tiffin3 | 0 | 1,767 | mean 1.00000, min 1.0000 (bit-exact) | mean 0.99994, min 0.9994 | — | 23.5 / 22.2 / 20.6 |
| tea0 | 7 | 1,671 | mean 1.00000, min 1.0000 (bit-exact) | **mean 0.99569, min 0.8780, 334 frames < 0.99** | bit-exact | 36.0 / 35.2 / 32.0 |
| apmap30 | 3 | 900 | mean 0.99937, min 0.9852 (1 frame) | mean 0.99850, min 0.9597 (4 frames) | mean 0.99963, min 0.9658 (1 frame) | 43.1 / 48.0 / 50.4 |

- **0.9.7 passes.** It is bit-exact on three scenes, and 0.9.7 against itself is bit-exact too. apmap30 does
  not render the same twice, even on 0.8.208, where the min is 0.9658 at 25.17 s. 0.9.7's one frame below 0.99
  is inside that noise.
- **0.10.10 fails on footage.** The motion-graphics scenes match. The difference is all in `<video>` footage,
  starting at the first `loop` clip that is shorter than its slot (38.6 s onward). The same source frames are
  picked, with no time shift and no level or colour shift (YAVG/UAVG/VAVG equal), but the footage pixels
  differ slightly (about 0.994–0.997 SSIM on the footage band). At the loop point of a 7.38 s, 29.97 fps clip
  (54.40 s) a different source frame is drawn (SSIM 0.878). 0.10.10 is also **not deterministic** on tea0:
  against itself the mean is 0.99921, with 23 frames < 0.99. The likely cause is v0.9.40 ("a local render
  extracts each video at about the size it is shown") and later frame-extraction changes. This is not
  bisected.
- **Why not 0.10.10.** Besides the footage drift, pnpm's minimum-release-age gate refuses every 0.10.x newer
  than a day, so it would need a `minimumReleaseAgeExclude` entry. Re-run this regression before moving past 0.9.x
  and look at frames at footage loop points, not only the mean.
- Scenes, renders and SSIM logs were kept in the session scratchpad. They were not committed.

**New in 0.9.7 that `ve` does not use yet:**

| Command | What it does | Note |
|---|---|---|
| `hyperframes render --start S --end E` | Renders one span of the film; the clip starts at 0 and carries that span's audio | Needs MP4, a whole frame rate (24/25/30/60) and SDR. Use it to re-check one scene without a full render |
| `hyperframes measure probe\|cuts\|events\|frames\|extract\|curve\|energy\|ink\|look\|face\|sync` | Measures a video file as JSON | `measure cuts` found the same top cut as ffmpeg `scdet` in 1.1 s (tool-lab OpenMotion probe 3) |
| `hyperframes diff <reference> <yours>` | Frame-by-frame SSIM of a render, or of a project folder captured at the reference's frame times, with worst moments, cuts and segments | `--at` limits it to given seconds. A possible replacement for the hand-rolled ffmpeg `ssim` above |
| `hyperframes preview [dir]` (Studio) | Local preview server with a timeline. Dragging a clip writes its new `data-start` into `index.html` | Loopback only (`--port`, `--background`, `--stop`, `--no-open`). Studio also rounds the root `data-duration` to 2 decimals (49.533 → 49.53), so a `ve` re-import must accept that |
| `hyperframes reverse` | Opens a reverse-any-video run with HeyGen | Sends data to HeyGen. Not for `ve` |

**Telemetry.** HyperFrames sends anonymous usage telemetry by default. Set `HYPERFRAMES_NO_TELEMETRY=1` or
`DO_NOT_TRACK=1` to turn it off. The 0.9.7 CLI checks both. 0.9.93 later made every code path honour them
the same way. `hyperframes telemetry` manages the setting. All runs above had both set.

## Making the scene render faster: findings, 2026-12-02 (step 1 tested)

**Where the time goes.** During a live render the Chrome renderers used 0.75–1.75 cores each, the RTX 3050
showed 0% use, and about 15 GB of the 30 GB of RAM was free. Frame capture (`Page.captureScreenshot`) is drawn,
read back and saved on the CPU. More CPU cores (more workers) is the only hardware upgrade that helps. More RAM
or a bigger GPU does not.

**Settings HyperFrames 0.8.208 already has (`hyperframes render --help`):**

| Setting | Uses | Expected | Note |
|---|---|---|---|
| `--experimental-fast-capture=true` | GPU | Up to ~2× on capture (vendor claim) | On by default only on macOS with a hardware GPU. Falls back to screenshot capture if its self-check fails. HyperFrames PR #1052 reports that this capture flickers with more than one worker. Check frames, not just time |
| `--frames-cache-dir=/dev/shm/hf-cache` | RAM disk | Small to medium | Puts unpacked stock-clip frames in RAM. Lost on reboot |
| `npx hyperframes benchmark` | — | Picks the worker count | Docs call 4 workers the usual sweet spot. We use 6 |
| `--quality draft` | — | Faster encode | Previews only |
| `HF_SEGMENTED_CAPTURE=true` + `--resume` | Disk | Resume a stopped render | — |

**Outside engines (web search, the makers' own numbers):**

| Tool | How | Claimed | Fit |
|---|---|---|---|
| [fullgpu-render](https://github.com/WassimAarab08/fullgpu-render) | Rust, NVDEC → wgpu → NVENC. JavaScript API, runs Remotion `.tsx`, not HTML | 60 s 1080p: Remotion 204 s, native 8.7 s (RTX 4050 laptop) | Needs NVIDIA (we have it). Early preview, 0 stars. No SVG, rotation, blur or masks. Telugu shaping (cosmic-text) untested |
| [Clipkit](https://www.clipkit.dev/bench) | Rust/wgpu native, or WebGPU + WebCodecs in the browser. JSON scenes | Median per video: native 3.4 s, Remotion 33.7 s, HyperFrames 107.2 s (macOS) | Linux/NVIDIA not stated. Full rewrite to JSON |
| Remotion, Revideo | Headless Chrome, like ours | — | Same bottleneck, no gain |
| FFmpeg CUDA filters (`scale_cuda`, `overlay_cuda`, `h264_nvenc`) | All on the GPU | Fast compositing | No animated graphics. Avoid `scale_npp` with `overlay_cuda` (green-line bug) |

**Plan, cheapest first:**

1. Tune HyperFrames: benchmark the worker count, then time a 30 s clip with normal capture, fast capture, and
   fast capture with the `/dev/shm` cache. Compare frames for flicker. If it wins, add it to
   `gpu_render_profile()`.
2. Hybrid render: render only the charts and stickers on a transparent Chrome layer (as `overlay_burn` already
   does for captions), and composite the stock footage with FFmpeg CUDA filters. Chrome then never decodes
   stock video.
3. Trial fullgpu-render in `tool-lab` on one tiffin scene. Check Telugu text and speed before any adoption.

### Step 1 results: HyperFrames tuning, measured 2026-12-02

**Verdict: no setting is a clear win, so `gpu_render_profile()` is unchanged** (`--gpu --browser-gpu --workers 6`).
Step 2 (hybrid FFmpeg CUDA compositing) and step 3 (fullgpu-render trial in `tool-lab`) are still open.

**Test clip.** The first 30 s of tea-stall-anna chunk 1 (scenes 3–4). It has five full-frame stock clips under
tally cards, Telugu text and CSS-animated stickers. It is 900 frames, 1080p30, `--quality looks`. Built by
copying `/mnt/data2/video-editor-data/projects/tea-stall-anna-v1/chunked/chunks/chunk_001` and setting the root
`data-duration` to 30. Wall-clock times on a quiet machine with HyperFrames 0.8.208 and the NVIDIA PRIME env from
`gpu_render_profile()`.

**What capture is in use today.** With `--browser-gpu` on this machine, Chrome already runs ANGLE on GL-EGL
(the NVIDIA card) in `beginframe` capture mode, not CPU `Page.captureScreenshot`. So the GPU is already in the
capture path.

**Worker count.** `npx hyperframes benchmark` only tries 2 and 4 workers, on software GL (SwiftShader). It is not
our profile: 2 workers took 62.6 s and 4 workers 72.4 s at standard quality. So we swept workers on our own
profile, warm cache, 1–3 runs each:

| Workers | 2 | 4 | 6 (current) | 8 | 10 | 12 |
|---|---|---|---|---|---|---|
| Times (s) | 44.1 | 29.7, 30.0, 29.5 | 31.1, 26.9, 26.0 | 25.1, 25.3, 49.5* | 32.9, 27.6 | 33.3, 28.4 |
| Median (s) | 44.1 | 29.7 | 26.9 | 25.3 | ~30 | ~31 |

\* An outlier, probably other load on the machine. 8 workers is about 6% faster than 6, which is within run-to-run
noise, so the default stays at 6. Override it per run with `VE_RENDER_WORKERS=8`.

**Capture variants** (6 workers, each run with a fresh "cold" frame cache and then a "warm" second run):

| Variant | Cold (s) | Warm (s) | Frames vs (a) |
|---|---|---|---|
| (a) current profile, disk cache | 37.7, 30.3, 30.6 | 30.8, 29.4, 29.1 | — (cold and warm renders are bit-identical) |
| (a) + `--frames-cache-dir=/dev/shm/...` | 29.9, 29.9 | 32.2, 25.8 | — |
| (b) + `--experimental-fast-capture=true` | 44.3 | 38.6 | SSIM ≥ 0.974. No visible difference in the frame diff |
| (c) b + `/dev/shm` cache | 39.2 | 36.3 | Bit-identical to (b) |

- **Fast capture is slower here (+25%) and does not engage.** Every worker logs `fast capture falls back to
  beginframe capture: css-animation detected`. Our captions, stickers and line-in effects are CSS `@keyframes`,
  which `drawElementImage` cannot draw. The extra time is the self-check and fallback.
- **Flicker check.** Frame-to-frame SSIM jumps below 0.9 are 259 in (a) and 258 in (b). They are shot cuts and
  motion in the footage, not flicker. PR #1052's multi-worker flicker did not show, because the fast path never
  ran.
- **`/dev/shm` cache: no measurable gain.** The extracted frames for this clip are about 307 MB, and the Linux page
  cache already keeps a warm NVMe cache in RAM. The default cache (`/tmp/hyperframes-extract-cache-<uid>`, on
  NVMe) is kept across renders anyway.
- **Where the time does go.** A warm 30 s clip takes about 27–30 s, close to 1× real time at 6 workers, and the
  benchmark's `time -v` showed about 340% CPU use. Capture is the remaining cost, so steps 2 and 3 (take stock video
  out of Chrome, or a native GPU engine) are where a real speed-up has to come from.

Re-run: the scripts are kept in the session scratchpad only. To repeat, copy the chunk as described above and run
`hyperframes render <dir> --gpu --browser-gpu --workers N --frames-cache-dir=<dir>` with the PRIME env set.

### Step 2 prototype: hybrid render (Chrome graphics layer + FFmpeg CUDA composite), measured 2026-12-02

**Verdict: it works and looks the same, but on this clip it is only about 11% faster (25.3 s → about 22.5 s).
That is not enough on its own to justify wiring it into `ve explain`.** Not wired in. The prototype script is in
the session scratchpad only.

**Method** (same 30 s tea-stall clip as step 1):

1. *Graphics layer.* A copy of the project with the seven `<video>` tags removed and `html, body, #root` set
   to `background: transparent`. HyperFrames renders it with `--format png-sequence --browser-gpu`, the way
   `overlay_burn` does captions. HyperFrames switches to `screenshot` capture for alpha output.
2. *Stock layer.* FFmpeg builds it from the same `assets/*.mp4`. Each shot is `-hwaccel cuda -stream_loop -1`
   (for `<video loop>`), then `fps=30,trim=end_frame=N`, and the shots are joined with `concat`. A later shot
   (higher z-index) owns frames from its own start. All five stock clips here are 1920×1080 already, so
   `object-fit: cover` is a no-op and there is no crop or scale to match.
3. *Composite.* `overlay_cuda` (main `yuv420p`, overlay `yuva420p`, both `hwupload_cuda`), then `h264_nvenc
   -preset p5 -rc vbr -cq 18`. The CPU fallback is `overlay` + `libx264 -crf 16`. The overlay PNGs are converted
   with `scale=out_color_matrix=bt709:out_range=tv`, so colours match the bt709 HyperFrames output.
   FFmpeg 6.1's `overlay_cuda` rejects an `nv12` main input with a `yuva420p` overlay, so the main must be `yuv420p`.

**Timing rule that has to match HyperFrames exactly.** A clip appears on the **first output frame whose time is
≥ `data-start`**, which is `ceil(start × fps)`, not `round`. Example: 21.767 s × 30 = 653.01, so frame 654. Local
frame *j* of the clip is HyperFrames' extracted frame *j + 1* (1-based files in the frame cache). Getting this one
frame wrong dropped SSIM in that shot from 0.94 to 0.60, from motion edges alone.

**Times (s, wall clock, quiet machine):**

| Pass | 4 w | 6 w | 8 w | 10 w | 12 w |
|---|---|---|---|---|---|
| Full Chrome render (step 1, median) | 29.7 | 26.9 | **25.3** | ~30 | ~31 |
| Hybrid: graphics layer, PNG sequence | 26.0 | 20.3–20.9 | 17.8–17.9 | 16.6–16.7 | **16.1** |
| Hybrid: composite, CUDA (`overlay_cuda` + NVENC) | | | | | 6.2–6.3 |
| Hybrid: composite, CPU (`overlay` + x264) | | | | | 16.9–17.2 |

- Best against best: full 25.3 s, hybrid 16.1 + 6.2 ≈ **22.3–22.8 s (about 11% faster)**. With the CPU composite
  the hybrid is slower than the full render.
- The graphics layer as `--format mov` (ProRes 4444) took 38.7 s, much slower than PNGs.
- Not measured: running the composite while Chrome is still writing frames would hide most of the 6 s.
  At best that is about 17–18 s, about 30% faster.

**Frames vs the current full render:**

- Telugu text, the semi-transparent tally/calc cards and the stickers look identical in close-up crops. Chrome
  draws the text in both paths, so shaping cannot change.
- Crop, zoom and timing of the stock shots match after the `ceil` fix. SSIM is 0.987 on the clean shots and
  0.93–0.95 on the handheld shot.
- The grainy shots score lower (SSIM 0.87–0.91, PSNR ~35 dB) with no visible difference at 5× contrast. That is
  the *current* render's loss, not the hybrid's. On an area with no graphics, the full render scores 0.919 against
  a direct decode of the source, the hybrid 0.958, and HyperFrames' own JPEG frame cache 0.975. HyperFrames feeds
  Chrome JPEG-extracted frames, so the hybrid is slightly *closer* to the source footage.

**Why the gain is small.** Taking video out of Chrome saves only about 30% of the Chrome pass, because Chrome
still screenshots every 1080p frame with alpha. Only 423 of the 900 overlay frames are distinct. HyperFrames'
static-frame dedup would skip the repeats, but it is disabled here (`no GSAP tweens ... running CSS/WAAPI
animation`), because our cards and stickers animate with CSS keyframes.

**What wiring it in for real would take:**

- *Split at compile time.* Compile each chunk twice: graphics-only (no `<video>`, transparent) and a stock-shot
  list (src, start frame by the `ceil` rule, frame count, loop, z-order, plus any crop/scale, opacity, transform
  or transition on the video elements). This clip had none of those; other scenes (Ken Burns, crossfades,
  `object-fit` on non-16:9 clips, picture-in-picture) need FFmpeg equivalents or must stay in Chrome. A scene with
  any video effect FFmpeg can't reproduce, or with graphics *under* the video or `mix-blend-mode` /
  `backdrop-filter` over it, has to keep the full Chrome path.
- *Composite and caching.* An `overlay_cuda`/NVENC compositor with a CPU fallback. Reuse `overlay_burn` and the
  PNG-sequence chunk cache (`chunk_cache.py`) for the graphics layer. The chunk hash would also have to cover the
  stock-shot list.
- *Pipeline the composite* behind the PNG writer to get the ~30% instead of ~11%.
- *Regression check.* Frame SSIM against the full render on a few stock-heavy and chart-heavy scenes.
- A bigger, independent lever: let HyperFrames dedup static frames. That would mean GSAP instead of CSS keyframes,
  or upstream support for CSS animations. It helps both paths.


## Raw-footage edits: `ve footage-edit` (from 2026-12-04)

A recipe or vlog video cut from the owner's own phone clips is now **an edit list YAML plus a narration
file**. You no longer write a `build.py` for each video. This is a port of the laddu video's `build.py`
(video-projects `videos/2026-12-04/nuts-laddu/`, commit e7c6224). Code:
`packages/pipelines/src/video_editor_pipelines/footage_edit/` (`edl.py` schema, `timeline.py` frame math,
`captions.py`, `graphics.py`, `render.py`). CLI: `apps/cli/.../commands/footage_edit.py`. Worked example:
`examples/footage_edit/nuts-laddu.yaml`. Tests: `tests/test_footage_edit.py`.

```bash
ve footage-edit edit.yaml                 # plan, gfx, segments, video, audio, captions, mux
ve footage-edit edit.yaml --only plan     # timeline table, voice-overlap warnings, total frames
ve footage-edit edit.yaml --only pauses   # pauses in each audio/sNN.mp3, to pick `vo` chunk bounds
ve footage-edit edit.yaml --only voice    # PAID: ElevenLabs for missing scene files (needs `tts:`)
ve footage-edit edit.yaml --preview       # half size
```

**Edit list.** Each shot has `clip` (Nth file of `footage`/`clips`, sorted), `in`, `out`, `speed` and `zoom`
(`push`, `pull` or `punch`), plus `focus: [x, y]`, `trans` (into the shot: `cut`, `dis`, `whip`, `flash` or
`fade`, each a whole number of frames), `label`, `label_at`, `step`, `title: N` (the title spans N shots),
`ycrop` (for portrait clips listed in `portrait`), `vo: [[scene, start, end, at]]` (a voice chunk anchored
`at` seconds into the shot) and `kitchen: {clip, at}` (a sound override). A shot can also be a `photo` with
`dur`, or `endcard: true` with `dur`. Top-level keys: `steps`, `title_card`, `endcard`, `list_overlay`
(ingredient chips timed after a voice chunk), `overlays` (free PNGs), `watermark`, `grade`, `style`, `audio`,
`encoder`. Relative paths resolve against the YAML's folder.

**Graphics.** Labels, step pills, the title, list chips, end-card text and a text watermark are drawn from
the YAML text into `out/gfx/`. A PNG with the same name in `gfx_dir` always wins. The port reproduces all 31
laddu PNGs pixel for pixel. A `watermark: {text: ...}` uses the owner's crop-proof placement: right side, set
in from the edge, at `y: 0.70`. The laddu video keeps its bottom-right PNG.

**What changed from `build.py`:**
- Photos are scaled, cropped and graded once to a 4K yuv420p `.y4m` still. libplacebo then does the
  per-frame zoom on the GPU, which replaces CPU `zoompan` at 4K (about 3 s per photo).
- The still must be YUV: from an RGB PNG, libplacebo shifted the tone curve and output full range, so the
  photo was about 5 Y levels brighter and its range was mixed with the clips.
- The end card is composed once and looped, instead of `boxblur` at 4K on every frame. Its frames are
  bit-identical to the old ones.
- The watermark is burned into the assembly pieces, which are re-encoded anyway. Mux is now a stream copy
  plus AAC (6 s, was 43 s). Changing the watermark re-runs only pieces and concat (about 50 s).
- Caches are keyed by a hash of their inputs (`seg/NN-<hash>.mp4`, `pieces/`, `aud/`, `stills/`), so
  editing one shot re-renders only that shot and the pieces next to it. Bump `_RECIPE` in `render.py` when
  the render recipe changes.

**Verified 2026-12-04 (laddu, clean rebuild, RTX 3050 Laptop):** **3 min 35 s** wall clock, against 4.6 min
for `build.py`. Stage times: segments 148 s, video 50 s, audio 9 s, mux 6.5 s. Peak RSS was 3.5 GB. The
output has 6,924 frames (230.80 s), matching the old render. The `.te.srt` is identical, and loudness is
−13.8 LUFS with a −0.9 dBFS peak on both. Against the shipped mp4: PSNR 37.9 dB on average, 28.6 dB at the
worst frame, SSIM 0.973. The lowest frames are fast push or punch shots (36, 37, 12) and the photos.
**Re-running the old `build.py` on shot 39 also gives 34.1 dB against its own shipped segment**, and the
`ve` segment matches that re-run to the same 34.1 dB. Run-to-run noise in NVDEC seeking plus NVENC
therefore accounts for the clip differences, not the port. Photos differ more (31–35 dB) because libplacebo
crops at sub-pixel positions where zoompan snapped to whole pixels.

**Open (next session):**
- Have the owner look at one photo shot and the end-card transition in
  `video-projects/videos/2026-12-04/nuts-laddu/out_ve/nuts-laddu.mp4`. Nobody has watched it yet.
- Point the `phone-vlog-edit` skill at `ve footage-edit` for narrated recipe and B-roll videos, then build
  the next raw-footage video with it.
- A vlog with no voice or music is handled in code but has not been rendered yet.
- Not run: the full test suite, and `ve footage-edit --only voice` (paid).
