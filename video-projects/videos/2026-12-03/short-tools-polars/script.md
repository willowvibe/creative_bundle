# Python, decoded · Tools #3: Polars vs pandas on the same 1 GB CSV (Short)

Slot: **Tue 22 Dec 2026 18:30 IST**. Swapped from the plan's UPI CSV (the 19 Dec data long isn't built, and ~100
monthly rows can't show a speed difference) to Tools #1's 1 GB `orders.csv` (17M rows), as Tools #2's end card says
("Polars against pandas, same CSV"). `demo/data/orders.csv` is a symlink to `../short-tools-duckdb/demo/data/`.

## Evidence (logged 3 Dec 22:07, quiet machine, load 1.6–3.7, file in page cache)

`demo/race.py` (fresh process per run, import timed apart), `demo/race.sh`; log `runs/race-20261203-220748.jsonl`,
10 rounds × 4 engines, alternating. Same top 10 in every run (Lucknow ₹2,139,296,206.51 first).
polars 2.2.0, duckdb 2.0.1, pandas 3.1.2 + pyarrow 26.0.1, Python 3.15.2, Ryzen 7 7735HS.

| engine | median | range | peak RAM (decimal GB) | cores used |
|---|---|---|---|---|
| pandas `pd.read_csv` + groupby | 0.96 s | 0.93–0.98 | 3.12 | 3.6 |
| Polars `pl.read_csv` + group_by | 0.52 s | 0.49–0.54 | 3.05 | 11.9 |
| Polars `pl.scan_csv` … `.collect()` | **0.26 s** | 0.25–0.28 | **1.20** | 13.0 |
| DuckDB (Tools #1 query) | 0.50 s | 0.50–0.51 | 0.77–0.84 | 11.1 |

Earlier first run (`runs/race-20261203-220602.jsonl`, 5 rounds, no DuckDB) matches.

**Warning found here:** Tools #1's afternoon races ran ~10× slower than these (pandas 8.6–15.4 s, DuckDB 4.8–5.7 s,
imports ~2.5 s). Re-running Tools #1's own `race.sh` at 22:06 gives pandas 0.96 s / DuckDB 0.50–0.59 s. Tools #1's
times are unrepresentative and its Short needs re-checking before upload (owner decides).

## Hook candidates (owner picks)

1. **"One Word Made Polars 3.7× Faster Than pandas"** — `read_csv` → `scan_csv`: 0.96 s → 0.26 s, RAM 3.12 → 1.20 GB.
2. **"Polars read_csv Is 2× Faster. scan_csv Is 3.7×."** — eager vs lazy as the lesson (eager keeps pandas-level RAM).

## Status

- 3 Dec: evidence logged; owner picked hook 1 ("one word, 3.7×"). Narration 785 ElevenLabs chars (one take).
- agy pass 1: fixed hook range/axis overlap, `explain()` taken from race.py (had `orders`; regenerated from the exact
  on-screen query, shown as a 4-line untruncated excerpt), loop crossfade stacking text, empty RAM card + early bars,
  "reads 2 of 7 columns" → "keeps" (a CSV is still scanned row by row). Title reframed honestly: the word alone is
  2× (0.52 → 0.26 s); 3.7× is against pandas → "Polars Was 2× Faster Than pandas. One Word Made It 3.7×."
- agy pass 2: two pills past the right edge, pandas card dim while narrated, CSV row truncated, note pacing. Fixed.
- v3 final: `short-tools-polars.mp4`, 55.3 s, −15.4 LUFS, peak −1.2 dBFS. `publish.yaml` for **Tue 22 Dec 18:30 IST**.
  NOT uploaded.
