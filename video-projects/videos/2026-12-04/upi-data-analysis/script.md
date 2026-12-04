# Python Decoder · Long: Your First Data Analysis Project in Python (UPI data)

Slot: **Sat 19 Dec 2026 18:30 IST**. Brief: `docs/superpowers/specs/2026-11-30-pythondecoder-next-set.md` § Long: first
data analysis project. Audience: beginners, many non-IT, many in India.

## Data (pulled 4 Dec 2026)

NPCI UPI Product Statistics, monthly (npci.org.in/product/upi/product-statistics). The page shows only 10 rows per
financial year (it drops April and May); the same NPCI feed with `page_size=20` returns all 12. Raw feed:
`runs/npci_api_raw_2026-12-04.json`; clean CSV `demo/data/upi_monthly.csv` = 128 months, Apr 2016 – Nov 2026
(`month, banks, volume_mn, value_cr`). Findings log: `runs/findings-2026-12-04.txt`.

## Findings (from code)

- Biggest month: **Oct 2026**, 25,466.70 Mn payments (≈2,547 crore), ₹31,52,929 crore.
- Growth: Nov 2018 → Nov 2026 **47×** (525 → 24,715 Mn); last 5 years 5.9×. Nov 2026 ≈ 824 Mn a day.
- Average payment (value ÷ count) is **shrinking**: ₹1,836 (Nov 2021) → ₹1,260 (Nov 2026). UPI went from rent to chai.
- Trap: Feb 2026 looks like a 1,309 Mn drop, but per day it **rose** (700 → 728 Mn/day): February has 28 days.
  Same every February. Nov 2024 is a real per-day dip (535 → 516, after the October festive month).

## Beat outline (for the owner's OK; ~6–7 min, avatar on)

| Beat | Says | Shows |
|---|---|---|
| Hook (0:00–0:25) | "In October, Indians made 2,547 crore UPI payments in one month. And the average payment keeps getting smaller. I found that with 30 lines of Python. Here's how you build it, step by step." | The volume line chart rising; "₹1,836 → ₹1,260" pill |
| Problem (0:25–0:50) | First project ideas are fake datasets. Use real data you care about: every UPI payment in India is counted by NPCI and published every month. | NPCI page capture; the 128-row CSV |
| Step 1: read the file (0:50–1:50) | Open the CSV with `csv`, turn each row into numbers (things you already know: lists, loops, functions; card to the file-handling video). | Real terminal: rows read, first/last month |
| Step 2: three questions (1:50–3:40) | Q1 how much did UPI grow? Q2 which was the biggest month? Q3 how big is an average payment (value ÷ count, crore and million explained)? | Each function + its real output; diagram for the unit maths |
| Step 3: one chart (3:40–4:30) | matplotlib line of monthly volume, ten lines. | The chart building up |
| Catch (4:30–5:20) | "My chart said UPI drops every February. It doesn't: February has 28 days. Divide by days." Real dips vs calendar dips. | Feb bars before/after per-day; Nov 2024 the real one |
| Next step: pandas (5:20–6:10) | The same three answers in pandas, a few lines each, as what you learn next. | Side-by-side plain Python vs pandas, same outputs |
| Close (6:10–6:45) | Data analyst path: Python basics → this project → pandas → charts → SQL. Download the CSV from the description. | Roadmap diagram; end screen |

Rules carried: every number from a real run (`capture_outputs.py`), cite NPCI + pull date on screen and in the
description, English avatar, section cards, no burned subs, EP1 music beds.

## Build log

- 4 Dec: outline OK'd by the owner. Demos in `demo/` (`upi.py` 35 lines plain Python, `chart.py` matplotlib,
  `per_day.py` calendar check, `upi_pandas.py`), all run with `uv run` (uv 0.13.10, Python 3.15.2, pandas 3.1.2,
  matplotlib 3.11.2). `screen/capture_outputs.py` → `screen/outputs.json` (all steps rc 0) + `screen/upi_chart.png`.
  Every narrated number matches those outputs.
- Narration `audio/narration.txt` (~5:30 est.); not generated yet, waits for the owner's yes on the character quote.
- 4 Dec: narration generated (owner's yes): 4,670 ElevenLabs chars, one take, voice Harish – Professional,
  eleven_multilingual_v2, speed 1.0 (`audio/make_narration.py`) → 5:31.7; compressor + loudnorm → `audio/narration.wav`
  −16.6 LUFS. Word timings `audio/align_words.py` (faster-whisper medium.en, pause-to-pause chunks) →
  `audio/words.json` (767 words). Whisper invented 32 words in silent gaps ("Thank you for watching", "please
  subscribe…", "world", "links"); wide-window re-transcription confirmed the audio is clean, so they were removed (raw
  kept as `audio/words_whisper_raw.json`). Remaining transcript diffs are digits and US spellings only.
- 4 Dec: screen track (`screen/upi_build.py` timeline on EP3's `render_scenes.py`) → avatar → bumpers → SFX → mix
  = `out/upi_v3.mp4` 5:47, −16.8 LUFS (EP3 was −16.2). Captions `make_srt.py` → `out/upi.en.srt`.
- agy QA pass 1 (v3) must-fixes, all applied: **February claim** — Feb dipped only 2021–2026 (2018–2020 rose; the 2020
  circle sat on the April 2020 lockdown dip) → the catch chart now starts in 2021, where it is true 6/6 (per day Feb >
  Jan in every one of those years); NPCI table under the avatar and the section card → card earlier, page framed
  above the avatar; section cards over code → big card moved into the terminal band; caption punctuation → SRT
  re-punctuated from narration.txt (timings kept). Also: `key=lambda` callout, roadmap icons. Not changed: bubble
  placement (avatar module), terminal reveal order (outputs land on their question already).
- agy QA pass 2 (v4): all four pass-1 fixes verified; numbers all match. New must-fix (from the lower cards): card over
  the chart's year labels → chart axis raised (y1 810). Also: NPCI scroll starts sooner, lambda callout 3.6 s (no
  overlap), pill "February 2026: only 28 days" (2024 was a leap year). → v5 render.
- v5 final: `out/upi_v3.mp4` = `upi-data-analysis.mp4`, 5:47.7, −16.8 LUFS, peak −4.1 dBFS; captions `out/upi.en.srt`
  (121 cues). `publish.yaml` drafted for Sat 19 Dec 18:30 IST. NOT uploaded; waits for the owner. Thumbnail not made yet.
- 4 Dec: thumbnails (Flow, 0 credits): owner picked `thumb/flow/upi_06_1280.jpg` (YOUR FIRST DATA PROJECT).
