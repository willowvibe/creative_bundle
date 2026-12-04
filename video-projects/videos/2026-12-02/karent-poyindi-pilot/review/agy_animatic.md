# agy review — animatic v1 (silent, 2026-12-03)

Sent a scratch copy of `animatic/animatic_v1.mp4` + `shots.json` + `script.md` (gemini-4-hydrogen-high, Multi-CLI).
Verdict: fix. Telugu subtitle spelling: no errors reported (after the libass complex-shaping fix).

| Where | Finding | Sev | Check | Action |
|---|---|---|---|---|
| s15 | groan subtitle 2 s before the frame brightens; a global lift doesn't read as house lights | high | CONFIRMED (99.0 vs 101.25 s) | **fixed v2**: brighten from 99.0 s, line at 100.4 s. House lights come from the real Veo motion |
| s16 | narration runs to 2:00, no end-card hold, no సబ్‌స్క్రైబ్ card | high | CONFIRMED | **fixed v2**: narration ends 115.5 s, end card 115.5–120 s |
| s08 | 11 s on an empty roof stalls | medium | CONFIRMED (taste) | **owner**: cut to ~5 s or have the family arrive in shot |
| s04–s06, s09–s10 | 8-s single-action shots hold too long | medium | CONFIRMED (taste) | **owner**: 4–5 s each would give ~25 s back for the 3–5 min episode's extra beats |
| s04 | lantern already glowing before the match | medium | CONFIRMED (known) | motion prompt: "the wick catches and the glow swells"; no clean still in 4 tries |
| s07 | Nanna faces out of the kitchen while calling the family | low | CONFIRMED | kept (he is calling them from the doorway) |
| s09–s12 | food continuity: empty plates → full plate; whole appadam → two halves | low | CONFIRMED | kept for the pilot; the full episode adds the serving and breaking beats |

v2 frames checked at 100, 101.5 and 117 s: the line follows the lift; the end card is centred and fully visible.
