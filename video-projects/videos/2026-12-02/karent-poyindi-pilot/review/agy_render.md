# agy — render reviews (2026-12-03)

## v2 (92.6 s) — verdict fix
v1 frame check (mine) first fixed: Flow sparkle/AI badge visible bottom-right (crop 4% → 10%), bulb stayed lit after the
power cut (soft dark ellipse after 2.5 s), end-card sub-line contrast (boxed).

| Where | Finding | Type | Check | Action (v3) |
|---|---|---|---|---|
| s04 | match leaves his hand at ~1 s and reappears in the other hand at 3.4 s; strike SFX late | basic | CONFIRMED (frames) | H3 re-roll seed 11 "shakes the match out"; SFX at 0.0 |
| s06 | metal clinks in the sizzle while the ladle is in the air | basic | CONFIRMED (they're inside the sizzle SFX) | sizzle regenerated "no metal clinks" |
| s16 | end card readable only ~2.3 s | basic | CONFIRMED | s16 19 → 22 s, ~5.5 s hold |
| s05 | pump roar louder than the picture | improvement | CONFIRMED | −4 dB |
| s13 | palm-fan whoosh buried | improvement | CONFIRMED | +5 dB |
| s01→s02 | 20 dB room-tone drop after the power-off drone | improvement | CONFIRMED | drone cut to 1.2 s |
| s16 | AI label drops before the end | improvement | CONFIRMED | label to the end |
| s09 | Nanna's towel missing | improvement | CONFIRMED | kept |
| tails | 0.5–0.75 s frozen holds after lines | improvement | CONFIRMED | kept |

## v3 (95.6 s, −14.4 LUFS, −1.3 dBTP) — verdict pass
Full-file call timed out at 900 s; sent the changed stretches (11–29 s, 57–95.6 s). Every fix landed; no new problems
(no clicks, black or frozen frames; voice ~6 dB over music).
