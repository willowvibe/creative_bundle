# Upwork intro — production log

Model: Flow **Omni 1.2 Flash**, 36 credits per ~10.9 s take (8 s setting). Avatar: Flow **Me Avatar**.
Approved design: `social-media/upwork/drafts/2026-11-21-intro-video-flow-design.md`.

## Takes

| File | Scene | Speech line | STT check |
|---|---|---|---|
| clip-01 | A test | "Hi, I'm Harish…" | OK, but bland background / 1.1 model — unused |
| clip-02 | A test | "Hi, I'm Harish… data pipelines from breaking." | **USED for scene A** — wide workstation, natural beard, speech complete |
| clip-03 | A test | same | **FAILED** — dropped "and keep their data pipelines" — unused; trim instruction dropped at Harish's request |
| clip-04 | B1 | "This is one of my open-source tools… answers from your documents," | OK |
| clip-05 | B2 | "with citations to the exact passage… eval you can rerun:" | OK |
| clip-06 | B3 | "…87.5% of the time in the top five results." | **FAILED** — dropped "of the time" — retry |
| clip-07 | C1 | "On the pipeline side… Airflow, dbt and your warehouse" | OK |
| clip-08 | C2 | "and gives you a health score with a fix list." | **FAILED** — heard "fixed list" — retry |
| clip-09 | D1 | "I have worked… Airflow, dbt, Postgres, Snowflake and BigQuery." | **FAILED** — dropped "Postgres, Snowflake" — split |
| clip-10 | D1a | "I have worked in Python and data engineering for more than seven years." | OK |
| clip-11 | D1b | "Airflow, dbt, Postgres, Snowflake and BigQuery." | **FAILED** — improvised extra sentences |
| clip-12 | D1b retry | "My main tools are Airflow, dbt, Postgres, Snowflake and BigQuery." | OK |
| clip-13 | D2 | "I quote a fixed price… run it without me." | **FAILED** — "My quota fixed price… run in BigQuery" — reworded retry |
| clip-14 | D2 retry | "I charge a fixed price with milestones… run it without me." | **FAILED** — tail garbled, "run and be querying…" |
| clip-15 | D2a | "I charge a fixed price with milestones for every project." | **FAILED** — "…for every and big query" — project context bleed |
| clip-16 | D2a (new project) | same | OK — fresh project removed the context bleed |
| clip-17 | D2b | "I document everything, so your team can run it without me." | OK |
| clip-18 | E1 | "If your pipelines are flaky, or you want to ask your documents questions," | OK — stray sentence starts 6.27 s, trim at 6.0 |
| clip-19 | E2 | "send me a message here on Upwork and I will reply with a plan." | OK — added "give your review"; trimmed at 6.54 s with fade |
| clip-20 | B3 retry | "On its test set, the right source appears in the top five results 87.5% of the time." | **FAILED** — "the writes appears" (both STT) — reworded retry |
| clip-21 | B3 retry 2 | "…it finds the correct source in the top five results 87.5% of the time." | OK — dropped "On its test set"; reads naturally after B2; trimmed 5.9 s |
| clip-22 | C2 | "and gives your pipeline a health score out of 100, plus a list of fixes." | **FAILED** — "gives you a pipeline a health score" — reworded retry |
| clip-23 | C2 retry | "and scores your whole setup from 0 to 100, with a list of fixes." | pending |

## Credits

Started 1,050. **Remaining after the last take: 224.** Spent **826** across 23 takes (the ~11 s Omni 1.2 takes billed above the 36-credit / 8 s quote, and several lines needed retries).

Final master: `render/upwork-intro-final.mp4` — 71.7 s, 1920×1080, 24 fps, −16.5 LUFS, −1.8 dBTP, clean captions, Rameau bed.

Watermark: Flow's right-edge sparkle could not be removed cleanly (glow leaves a soft patch under every inpaint/delogo test). At Harish's choice, the seven visible avatar segments were cropped 1540×866 from (100,0) and scaled back to 1080p; demo inserts stay full-frame. This removes the sparkle with no smudge at the cost of ~19 % of the avatar framing.

Deliverables: `render/upwork-intro-final.mp4`, `render/upwork-intro-final.srt`.

## Notes

- **Hair/beard drift:** every clip is generated independently; Flow has no memory between takes. The trimmed-beard instruction fought the reference photo and made the drift worse. On 2026-11-21 Harish asked to drop the trim; all remaining takes use the avatar's natural beard and clip-02 as scene A.
- Flow's sparkle watermark is required in this region; leaving it in.
- Omni 1.2 is the only model that accepts the real-person Me Avatar (Veo refuses it as "prominent people").
- Long lines are being split at sentence boundaries; verify every take with STT before assembly.
- Prompt clause "says only this line, nothing else" added after a short take improvised extra sentences.
