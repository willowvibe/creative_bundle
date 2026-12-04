# New video types and capabilities (ideas, 2026-12-02)

*Status: ideas and findings, nothing built yet unless marked. Owner reviews before any of it is planned for real.*

Sources:
- three Instagram references the owner sent: @tonistelk `DgKRNgPSUid`, @claude.rishi `DgM3cHSS841`, @buildwithneej
  `DgQ4MHOm8sG`;
- a YouTube reference (Annam, `Q3FlnQRBVuw`);
- the five ArtCraft MCP servers, checked live;
- the OpenMotion trial (`../tool-lab/trials/2026-12-02-openmotion/README.md`).

## Ranked ideas

| # | Idea | Built from | Effort | Notes |
|---|---|---|---|---|
| 1 | **Style-switch list reel**: one subject restyled 5–10 ways, numbered list rail, end grid + comment CTA | Flow/PoYo reference stills → PoYo image-to-video → HyperFrames list layout | low | Reference cut timing measured: `../tool-lab/trials/2026-12-02-openmotion/probe1/MOTION.md`. Needs a list-rail layout and an "N styles from one reference" step. Generic style names only ("toy bricks", never a brand) |
| 2 | **URL → clips**: link or long video → captioned vertical clips | `yt-dlp` ingest (not in `src/` today) + `shorts_factory` + FilmCraft review | medium | Trial claude-shorts / AutoClip in tool-lab first (REGISTRY rows added) |
| 3 | **Carousel export**: an explainer's cards as numbered 1080×1350 slides + CTA slide | HyperFrames stills | low | Two of the three references were carousels |
| 4 | **VectorCraft stickers on demand** for the sticker-icon rule; editable SVG charts (`create_graph`) | VectorCraft MCP | low | Fills missing stickers in the same style |
| 5 | **AniCraft presenter character** (walk, point, talk loops as library symbols) | AniCraft MCP | medium | Overlaps the synfig rigging trial; AniCraft is scriptable |
| 6 | **SoundCraft mix session** per video (voice, bed, SFX, ducking automation) | SoundCraft MCP | low | Editable levels instead of re-running `mix.sh` |
| 7 | **EffectCraft editable export / title-logo-lyric sequences** | EffectCraft MCP | low | Today's trial verdict: editable export target, not the compositor. **Don't** give EffectCraft automation roots: with roots, scripts are refused |
| 8 | **Animated period stories** (e.g. 90s Telugu food life) | Flow stills (free) → **H3 on Modal** (lip-sync, and I2V for shots with people) + **Wan 2.2 on Modal** (object/scene motion), ElevenLabs voices + SFX, `assemble.py` | medium | **Done 2026-12-03:** pilot 1:36 (≈ $3.6) and episode 1 3:05 (≈ $4.1 more) for DeveeKitchen, owner approved: `../video-projects/videos/2026-12-03/karent-poyindi/` |

## Lessons from కరెంట్ పోయింది (pilot + episode 1, 2026-12-03)

- **Owner direction: motion, nostalgia and sound over dialogue.** The episode keeps 8 short lines; every new beat is
  wordless (food close-ups, 90s rituals) carried by ~35 ElevenLabs SFX and a wordless hummed lullaby.
- **Models (on Modal):** H3 lip-sync works on painted 2D faces (no smear) once the prompt asks for open eyes, a still head
  and closed lips in pauses; H3 fed a silent track is the best I2V for shots with people (beat Wan 2.2 in an A/B);
  Wan 2.2 is good for objects and scenes but breaks object physics (reverse a clip when the action runs backwards, or cut
  to its clean seconds).
- **Flow stills:** short prompts (no long "no …" lists), references via the ingredient picker's search, verify by
  thumbnail; the grid is finish order and lazy-loads; crop 10% bottom-right for the sparkle (16% if the camera drifts).
- **QA:** agy at every stage; send renders in ~95-s halves (full files time out at 900 s). Continuity is the main risk:
  power off = no electric light, Bujji's plaits, Nanna's towel, the moon, the sheet across the last two shots.
- **Cost:** pilot ≈ $3.6, episode ≈ $4.1 more (Modal ≈ $7.4 of a $9 ceiling, wall-time estimates).

## Reference: Annam "90s tiffin kadai life" (Q3FlnQRBVuw), measured 2026-12-02

- 14:39, 1080p, 1.14M views in 11 days on 62.8k subscribers.
- Painted 2D illustration, the same family and shop in every scene, real motion in every shot (image-to-video).
- Cuts about 6–15 s apart, so roughly 90–130 clips.
- Audio: Tamil character dialogue (~60 lines), long SFX-only stretches, a 3-line narrated close.
- The format "cozy 1990s Indian village" is huge (power-cut dinner 6.4M on 26.4k subs), but almost all of it is
  wordless or English/Hindi. **Telugu dialogue versions are a gap.** Avakaya is taken in Telugu (Funmoji 2D, 2M ×2).

**Cost model for a 14½-minute film** (`pricing.yaml` + drama-studio's measured Ep1 v2):

| | Lean | Typical | Premium |
|---|---|---|---|
| Stills | $0 (Flow) | $7 (PoYo) | $7 |
| Motion (~530 s) | $4–10 | $42 (Veo 3.1 Lite) | $210 (Veo 3.1) |
| Talking shots (~350 s) | $5 | $14 (H3) | $25 |
| Voices, SFX, music | ~$1 | ~$2 | ~$3 |
| Retries | +$3 | +$17 | +$70 |
| **Total** | **≈ $15–20** | **≈ $40–80** | **≈ $300+** |

- Lip-sync is the lever: it was 77% of drama Ep1 v2's spend.
- Off-screen lines and SFX-only shots need none.
- PoYo's Veo 3.1 listing at $0.018/s is unconfirmed; re-quote with `ve estimate`.
- Open risk: H3 lip-sync on painted 2D faces is untested (the pilot's $0.15 probe answers it).

## Python Decoder improvements (ranked)

1. **Port the screen track to HyperFrames as `ve tutorial`.** This closes `#372`. Timing gets fixed by dragging in
   Studio, `render --start/--end` re-renders only a part, and `snapshot` replaces still renders. HyperFrames 0.9.7 is
   on `main` (8f193c2).
2. 2–3 Shorts per episode, e.g. the uv race (pip 19.2 s vs uv 4.7 s).
3. A SoundCraft mix template with the approved levels (bed ≈ −34 LUFS under speech, SFX +5.3 dB).
4. VectorCraft charts and custom icons for the diagram screens.
5. EffectCraft intro and outro bumpers.
6. AniCraft avatar gestures (pose changes, **not** the rejected head bounce; show the owner a sample first).
7. A carousel per episode.
8. A Motion.md and style card for the ByteMonk diagram look.

Also check `hyperframes measure sync` / `audio` (seen in help only), and EP1's retention before choosing.
Details: `docs/TECH_TUTORIALS.md` → Open items.

## Tooling facts learned

- **ArtCraft MCPs:** filmcraft, effectcraft, anicraft, soundcraft and vectorcraft run as Flatpak `ai.storyteller.*`
  in headless mode, with `ui_*` tools only in bridge mode.
  - Folder access: Flatpak `--user` overrides make the repos read-only, and `video-projects` and
    `/mnt/data2/video-editor-data` writable.
  - AniCraft's own roots live in `~/.claude.json`: several read roots, one write root (`video-projects`).
  - Undo: `flatpak override --user --reset ai.storyteller.<app>`.
- **HyperFrames telemetry:** it reports anonymous usage to PostHog by default (`~/.hyperframes/config.json`
  `telemetryEnabled: true`). Opt out with `HYPERFRAMES_NO_TELEMETRY=1` or `DO_NOT_TRACK=1`. Not changed globally;
  owner's call.
- **OpenMotion:** parked as an app, two ideas adopted (part), and it led to the HyperFrames 0.9.7 upgrade. REGISTRY
  row in tool-lab.
