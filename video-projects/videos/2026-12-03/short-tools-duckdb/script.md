# Tools #1: DuckDB on a 1 GB CSV

Short for **Tue 8 Dec 2026, 18:30 IST** (December plan: `docs/superpowers/specs/2026-12-03-pythondecoder-december-shorts.md`),
playlist "Python, decoded". Record and render by Sun 6 Dec. Nothing uploaded without the owner's yes.

## Demo (`demo/`, all local, $0)

- `make_data.py 17000000` → `data/orders.csv`: 17M fake orders, **1.00 GB** (seed 0.42; owner chose generated data,
  3 Dec). Columns: order_id, order_ts, city (20 Indian cities), category, payment, qty, amount. Gitignored.
- `race.py pandas|pandas_usecols|duckdb`: one fresh process; revenue + orders per city, top 10. Times read + group
  (not interpreter start); peak RSS from `getrusage`.
- `race.sh`: warms the page cache once, then 3 rounds alternating engines → `runs/race-*.jsonl` (machine facts first).

## Evidence

**Fair race: `runs/race-20261203-1740.jsonl`** (5 rounds, alternating engines, page cache warm; import timed apart).
AMD Ryzen 7 7735HS, 16 threads, 30 GB RAM; duckdb 2.0.1, pandas 3.1.2, pyarrow 26.0.1, Python 3.15.2.
Same top 10 from every run (Lucknow 2,139,296,206.51 from 851,728 orders).

| Engine | Read + query, 5 runs (s) | Median | Peak RAM |
|---|---|---|---|
| pandas `read_csv` + `groupby` | 14.80, 15.39, 13.72, 14.52, 13.45 | **14.5 s** | **2.98 GiB (3.1 GB)** |
| pandas with `usecols=["city","amount"]` | 18.86, 19.00, 18.93, 19.05, 19.01 | 19.0 s | 0.88 GiB |
| `duckdb.sql(...)` on the CSV | 5.14, 4.84, 5.35, 5.07, 5.04 | **5.1 s** | **0.97 GiB (1.04 GB)** |

DuckDB: **~2.9× faster, ~a third of the RAM.** `usecols` cuts pandas' RAM but made it *slower* here (19.0 s).
Stage split for pandas (one run): read_csv 4.9 s, groupby on the text `city` column ~11 s.

### Discarded runs (why the first numbers were wrong)

- `race-20261203-1653`: pandas ~100 s. pandas 3 stores text as pure-Python strings without pyarrow. pyarrow added.
- `race-20261203-1704` and `-1728` (pandas 27.6 s, DuckDB 6.7 s): the timer included `import pandas`, which took
  **11 s** because this shell sets `PYTHONDONTWRITEBYTECODE=1`, so pandas' bytecode was never cached and was
  recompiled on every import. Fixed with `compileall` on the demo `.venv` (import now 2.5 s) and the import is
  timed apart. The first narration (28 s / 6.6 s) was built on these and is obsolete.
- The plan's "~1 s" claim: does not hold on this laptop (5.1 s).

## Hook (owner: club both, 3 Dec), numbers to re-confirm after the fair race

"pandas took 14.5 seconds and 3 GB of RAM on my 1 GB CSV. DuckDB took 5.1 seconds and a third of the RAM.
Same answer." Muted first 2.5 s: two timers + two RAM bars, DuckDB done first.
(Superseded: the 28 s / 6.6 s version and its `audio/narration*.wav`, `words.json`.)

## Next

Owner picks the hook → narration (ElevenLabs API, subscription) → real terminal recordings of the race (xterm on
Xvfb, same rig as CC60) → `make_short.py` from the CC60 template → agy QA → upload pack (owner's yes to upload).

## Status (3 Dec, 18:40)

- Narration re-made with the fair numbers (`audio/narration.wav`, 56.0 s, 795 ElevenLabs chars; old take in
  `audio/obsolete_v0/`); captions aligned (`audio/words.json`).
- On-screen takes: 10 tries each of `pandas_top10.py` / `duckdb_top10.py` (`runs/takes/tries.log`) never printed
  exactly 14.5 / 5.1: pandas 11.3–17.5 s, DuckDB 5.2–6.6 s. Cause: background load (load average 12; `hermes` at
  ~126% CPU). Waiting on the owner's call: build the terminal panels from the fair race's median runs, retry on a
  quiet machine, or round the narration.

## v1 + agy QA (3 Dec, 19:10): numbers not stable, v1 must not ship

- v1 render `out/tools_duckdb.mp4` (56.7 s, −16.1 LUFS) built on race-1740 (pandas 14.5 s / DuckDB 5.1 s).
- agy QA: ghost caption in the loop fade, lone-word caption cues, two-word highlights, "use cols" heard as "use
  calls", "DuckDB" slurred, harsh typing clicks, and: stage split (≈5 + ≈11 s) and "1 core vs 16 cores" were not
  logged; calling usecols "the pandas fix" without trying `engine="pyarrow"` looks rigged.
- Follow-up race `runs/race-20261203-1901.jsonl` (5 rounds, 4 engines, read_s and avg_cores logged; load avg 7–8):
  pandas **8.96 s** median (read 5.2 s, avg 3.5 cores, 2.98 GiB); usecols 18.9 s (1.0 core, 0.88 GiB);
  `engine="pyarrow"` **19.3 s** (6.7 cores, 3.18 GiB: slower than the default here); DuckDB **5.44 s** (9.4 cores,
  0.96 GiB). Same top 10.
- So: DuckDB is steady (5.1–5.7 s across sessions) and RAM is steady (~3.0 vs ~0.95 GiB), but pandas swings
  8.6–15.4 s between sessions on this loaded laptop (ratio 1.6–2.9×). "pandas uses one core" is wrong (avg 3.5).
  Waiting on the owner's call.

## v3 (3 Dec, 20:00): stable-numbers story

- Owner chose the hook on the stable numbers. Narration v2 (`audio/narration.txt`, 830 chars, 58.5 s; old takes in
  `audio/obsolete_v0/`, `obsolete_v1/`), renderer rebuilt: range dot-strips, "what never moved" (RAM), pandas
  fixes (usecols, pyarrow engine), no core/stage claims. agy pass 2: numbers verified, v1 defects fixed.
- agy pass 3 caught a units bug: `peak_rss_mb` is MiB, and GB was computed as ×1024/1e6 (2.4% low). Correct
  decimal GB: pandas **3.12**, DuckDB **0.88–1.04**, usecols **0.95**, pyarrow **2.81–3.42**. Fixed in the
  renderer, `publish.yaml` and the on-screen scripts. (Its "stale captions at 38.5 s" claim was checked on the
  frame: no caption there.) The Evidence tables above still carry the old ×1024/1e6 GB figures; the GiB ones are right.
- Upload pack `publish.yaml` for Tue 8 Dec 18:30 IST, playlist "Python, decoded". Not uploaded.

## v5/v6 rebuild (3 Dec night) — afternoon numbers were ~10× slow

At 22:06 the same `race.sh` gave pandas 0.96 s / DuckDB 0.50–0.59 s, against 8.6–15.4 s / 4.8–5.7 s in the afternoon
(imports 0.25 s vs ~2.5 s): the whole machine was slow then (cause unknown: AC on now, nothing in the journal).
Owner chose to rebuild on quiet numbers. Quiet race `runs/race-20261203-221149.jsonl`, 10 rounds each:
pandas 0.92–0.96 s / 3.12 GB · DuckDB 0.51–0.55 s / 0.70–0.86 GB · usecols 1.81–1.83 s / 0.95 GB ·
pyarrow 1.67–3.17 s / 3.34–3.66 GB. New narration (814 chars, one take; old take in `audio/obsolete_v2/`), new
"Busy vs quiet" scene (afternoon runs shown as first runs, 9–16× slower; pandas RAM 3.12 GB busy or quiet).
agy pass 1 on v5: fixed DuckDB strip timing + labels, "9–16× slower" pill, stacked SFX, "~¼", "~2× slower", RAM card
"pandas RAM", pill pop-in, note pacing. Kept: narration "ten times slower, for both" (understates pandas) and "The
memory never moved" (card scopes it to pandas). v4 renderer kept at `out/make_short_v4.py`.
- v7 final (3 Dec night): agy pass 2 fixes (stray pops at "laptop"/end, code-card flash, pop spacing/alignment). `short-tools-duckdb.mp4`, 58.6 s, -15.2 LUFS. NOT uploaded.
