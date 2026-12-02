# agy QA of render v1 (4:06, $0.35 voice + music), 2026-12-02

Multi-CLI Ask-Antigravity (`gemini-4-hydrogen-high`), read-only. The full video timed out at 900 s, so it went in two halves
(0–2:05, 2:05–end). Claude checked each finding against the word times, `silencedetect` and an STT with timestamps.

## Engine QA (before agy)

| Finding | Done |
|---|---|
| text_overflow: scene 7 calc card too wide | shorter expressions (`2.5 g × ₹189/kg`, `₹280/రోజు ÷ 25 kg ఆకు`), label `కంపెనీలకి` |
| text_overflow: scene 2 headline wrapped to 2 lines | headline `400`, `కప్పులు` moved to the sub line |
| (Claude, frames) the chapter tracker covered the ₹15 and ₹3.15 waterfall bars | tracker removed from the script |

## agy, first pass

| Where | Finding | Sev | Checked | Done |
|---|---|---|---|---|
| scenes 3–7 calc rows | Rows and results show 5–18 s before they are spoken (fallback stagger) | high | CONFIRMED: the engine couldn't match "₹4.20" to 4.2 or "75 పైసలు" to 0.75 | engine: number tokens normalised, paise matched on "N పైసలు", optional calc `cue:`. Rows now land within 0.1 s |
| scene 10 నెలకి row | Early; narration says ₹67,000 against 66,840 | med | CONFIRMED | `cue: "67,000"`, lands at 191.40 s |
| scene 9 waterfall | Last 4 steps 2–4 s late | high | CONFIRMED by STT: the aligner stretched "అద్దె," over 4 s, because a comma with no pause took the sentence-end pause | engine: order-preserving phrase/pause matching. Scene 9 within 0.24 s of STT |
| scene 12 | 10 s with nothing moving | med | CONFIRMED | beat "పాలు ↑ → చాయ్ ↑" on అందుకే |
| end | Music cuts hard | med | CONFIRMED | engine: 0.5 s fade-in and 1.5 s fade-out; new `music_gain_db` (left at 0) |
| 1:17 | One black frame at a shot cut | med | CONFIRMED (the clips are clean; it's intermittent; a second one showed at 1:40 in the next render) | engine: shot overlap (in progress) |
| scene 7 కంపెనీలకి | 1.3 s early | low | CONFIRMED: last word of the scene, held by the 1.6 s minimum hold | accepted |
| scene 8 beat, scene 11 bar 1 | 1 s late / rises at scene start | low | re-check: bar 1 is a scene-entry animation | accepted |

## Re-check on the fixed render: **pass**

The waterfall steps are within 0.1 s of the audio. The నెలకి row lands on "₹67,000". The scene 12 beat is on అందుకే. The music fades
over about 1.5 s.

For the owner: the music bed still sits about 26 dB under the voice. `music_gain_db: 6` would lift it.

Final v1 (after the shot-overlap fix, video-editor commit after c50a44a): engine QA passes, blackdetect finds nothing, and ElevenLabs
usage is 9,805 characters, the same voice as before. Voice + music came to $0.35 in total.
