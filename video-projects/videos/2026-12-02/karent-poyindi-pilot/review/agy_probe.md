# Lip-sync probe s03 (Amma) — H3 on Modal, 2026-12-03

Inputs: `stills/picks/s03.webp` cropped 4% (sparkle) → `probe/s03_still.png`; ElevenLabs Janaki (`0U7pUcfIxJzwwTseQz75`,
probe pick, `eleven_v4`, `te`, tag `[calm, gently]` not spoken: local Whisper read the line back) → `probe/s03_amma.mp3`
(4.83 s, voice 0.20–4.43 s). `rpc run h3_lipsync --modal`, seconds 4.51 → 124 frames (5.17 s), seed 42, 0.6 MP
(1056×608), 176 s wall on H100. Finished clip `probe/s03_probe.mp4` (cut 4.51 s, hold, original voice laid back).

| Finding (agy) | Sev | Check | Note |
|---|---|---|---|
| Painted style holds: no smear, identity/jasmine/bindi locked, mouth closes after the line | — | CONFIRMED | the main probe question: **H3 works on 2D faces** |
| Eyes: half-shut / one-eye "winks" at 0.17, 1.4–1.5, 3.75–4.0 s; reads sleepy | high | CONFIRMED | prompt asked nothing about eyes; fixable by prompt + seed |
| Mouth not closed in pause 1 (1.03–1.43 s), anticipates phrase 2 | high | PARTLY: lips parted in a smile with a teeth strip, not mouthing | try "lips closed in each pause" |
| Head bobs on a still body | high | MILD: small nods | prompt "head still" |
| Teeth bar a bit bright/photoreal for the inked style | low | CONFIRMED (minor) | |
| Mouth opens 0.03 s before voice | medium | negligible | |
| Stove flame colour shift | — | WRONG per agy itself; my read: tips warmer than the still, minor | |
| agy route call: switch to reaction shots | — | not adopted yet | owner decides: one prompt-fixed retake vs reaction shots |

Spend: ElevenLabs ~70 characters (≈ $0.006; counter 9,983 / 56,936 before, not yet updated after);
Modal H100 176 s wall ≈ $0.19–0.25 (estimate at ~$3.95/h incl. cold start; check the Modal dashboard).
