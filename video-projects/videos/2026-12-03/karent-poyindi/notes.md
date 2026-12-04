# కరెంట్ పోయింది — episode 1 (3–5 min), from the passed pilot

Owner passed the 1:36 pilot on 2026-12-03 and asked for the 3–5 min episode. This folder reuses every pilot asset
(`../../2026-12-02/karent-poyindi-pilot/`: stills, sheets, voices, H3/Wan clips, sound, `edit/assemble.py`).

- Script: `script.md` (DRAFT v1, 25 lines, 17 new), `shots.json` (33 shots, 17 new, ≈ 3:23).
- Gates: 3 Script (Sarvam + agy) → 5 owner read-aloud → 4 new stills in Flow (free) → 6 build → 7 owner watch → 8 package.
- Model split (owner): H3 on Modal for shots with people acting, Wan 2.2 for object/scene motion.

## Script v3 ready for the owner's read-aloud (2026-12-03)

Sarvam read: 5 flagged, 2 applied (e09, e32), 3 rejected with reasons (`review/dialogue_check.md`). agy: 13 issues, all
applied (`review/agy_script.md`). 34 shots (18 new: 8 lip-sync, 10 motion), 25 lines (17 new), ≈ 3:27.

**Build quote (after the owner approves the script):**
| Item | Count | Estimate |
|---|---|---|
| Stills + Padma sheet (Flow) | ~20 + retakes | $0 |
| H3 lip-sync (Modal) | 8 lines × 1.3 takes × ~$0.24 | ≈ $2.50 |
| H3 I2V, shots with people (Modal) | 7 × 1.3 × $0.26 | ≈ $2.37 |
| Wan 2.2, object/scene shots (Modal) | 3 × 1.3 × $0.11 | ≈ $0.43 |
| **Modal for the episode** | | **≈ $5.30** (pilot already used ≈ $3.32 → ≈ $8.62 on Modal in total) |
| ElevenLabs voices (17 lines, Padma) + a few SFX | | ≈ $0.10 |
| Music | reuse the pilot bed (202 s) | $0 |

## v4 — owner: fewer dialogues, more motion, nostalgia and sound; Modal ceiling $9 (2026-12-03)

33 shots (16 pilot reused, 17 new wordless: 9 H3, 8 Wan), ≈ 3:26. Only words: 8 pilot lines + hummed lullaby + close.
Quote: H3 9 × 1.3 × $0.26 ≈ $3.04, Wan 8 × 1.3 × $0.11 ≈ $1.14 → **Modal ≈ $4.20** (≈ $7.52 in total of $9);
ElevenLabs hum + ~15 SFX ≈ $0.15; music bed reused. Stills free in Flow.

## Episode done (2026-12-03): `karent-poyindi.mp4` (3:04.8, 1080p24, −14.6 LUFS, −2.0 dBTP) + `.te.srt` + `_share.mp4`

Built with `motion_run.py` (H3/Wan on Modal), `edit/sound.py` (ElevenLabs SFX + wordless hum), `edit/assemble.py v4`.
agy: v1 fix → v3 pass → v4 pass (`review/agy_render.md`). Spend for the episode (wall-time estimates; check Modal):
H3 I2V 9 clips ≈ $2.27 + closing 15-s shot ≈ $0.63, Wan 11 clips incl. re-rolls ≈ $1.21 → **Modal ≈ $4.1** (≈ $7.4 with the
pilot, of the $9 ceiling); ElevenLabs SFX ≈ $0.15; Sarvam read ≈ $0.07; Flow 0 credits.
Next (owner): watch with sound (gate 7), then packaging: thumbnail, title, publish.yaml, schedule (gate 8).
