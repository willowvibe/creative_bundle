# Python Decoder: December 2026 Shorts plan (2 a week)

*2026-12-03. Owner's direction (3 Dec): two new Shorts a week, one Claude Code / agent Short and one data
engineering, Python, new tool or MCP Short. Replaces the Shorts rows of `2026-11-29-pythondecoder-shorts-series.md`
(calendar) and `2026-11-30-pythondecoder-next-set.md` from 3 Dec on; their format rules, hook pass and briefs still
apply. Long-video slots as rescheduled by the owner: MCP **Sat 5 Dec**, uv **Sat 12 Dec**.*

## Why this split

Live numbers, 3 Dec (yt-dlp): CC60 #1 "This One Line Makes Claude Code 3× Faster and Saves 60% Tokens"
(`gXimK1YgOB4`) had **1,100 views in its first ~6 h**, 11 likes, 46 s long. Decoded #1 (Python 3.15 lazy imports,
`X12xq_1j7nI`) had 15 views after 2 days. Before these, the channel's best was Challenge Ep-1, 409 views.

- Claude Code is what YouTube is testing the channel on, so a Claude Short goes out every week.
- "Python news" (version features) did poorly. The second slot shows **a practical tool with a measured
  before/after** (data engineering, Python tooling, MCP), not "what's new in 3.15". Pick the viewer's gain (faster,
  cheaper, less code), as CC60 #1 did.
- Drop Decoded #2 frozendict (was Thu 3 Dec). Challenge Ep-5 (max/min index, was Wed 16 Dec) becomes an optional
  extra, not one of the two weekly slots.

## Slots

- **Tue 18:30 IST: Tools & data** (data engineering / Python / new tool / MCP). Playlist "Python, decoded".
- **Fri 18:30 IST: Claude Code in 60s** (Claude Code / agents). Playlist "Claude Code in 60s".
- Sat 18:30: long video (weekly). Day-after cut-downs of long videos are **optional extras** (no new recording)
  and don't count towards the two.

## Calendar

| Date | Slot | Short | Real demo / numbers to capture | Links to |
|---|---|---|---|---|
| ~~Wed 2 Dec~~ | CC60 #1 | CLAUDE.md (live: 1.2K views in 12 h, 45.5% avg viewed) | done | MCP long |
| **Fri 4 Dec** | CC60 #2 | ✅ scheduled `Iem-zEzsvfU`: "I Cut Claude Code's Context From 93K to 32K Tokens. The Bill Didn't Move." | logged runs: 92,960 vs 32,096 tokens, $0.116 vs $0.120 (planned claim failed; honest result is the story) | MCP long (after 5 Dec) |
| Sat 5 Dec | Long | MCP server in Python (`R6XMc_unOYA`) | scheduled | |
| Sun 6 Dec | extra | Cut-down: "Claude answers from my database, and can't delete anything" | MCP video 3:32–5:37 | MCP long |
| **Tue 8 Dec** | Tools #1 | DuckDB: SQL on a 1 GB CSV in ~1 s, no database server | pandas `read_csv` + groupby vs `duckdb.sql(...)` on the same file; wall time, peak RAM | uv long (12 Dec) / MCP long |
| **Fri 11 Dec** | CC60 #3 | Your first Claude Code skill in 60 s | write one `SKILL.md`, show Claude picking it up unprompted; before/after output | MCP long |
| Sat 12 Dec | Long | uv (`_kHwgFG5Ce8`) | scheduled | |
| Sun 13 Dec | extra | Cut-down: pip 19 s vs uv 0.05 s | uv video 0:04–0:38 | uv long |
| **Tue 15 Dec** | Tools #2 | Run Python 3.15 next to 3.12 with uv (no breakage) | `uv python install 3.15`, both versions in one folder, `.python-version`; real install time | uv long |
| (Wed 16 Dec) | optional extra | Challenge Ep-5: find WHERE the max is | per `2026-11-30` brief | max & min Short |
| **Fri 18 Dec** | CC60 #4 | ~~Secrets hook~~ (Claude refused 5/5 on its own; parked) → **Claude Code headless in a bash loop** (built 3 Dec) | 20 files, 36 functions: 36 s 4-at-a-time, $0.054; "cents" in a paise shop | MCP long |
| Sat 19 Dec | Long | First data analysis project (UPI data) | per `2026-11-30` brief | |
| **Tue 22 Dec** | Tools #3 | Polars vs pandas on the same 1 GB CSV (built 3 Dec; UPI data too small) | scan_csv 0.26 s vs pandas 0.96 s, 1.2 vs 3.1 GB | data long |
| **Fri 25 Dec** | CC60 #5 | Plan mode before big changes | same refactor with and without plan mode; files touched, reverts, time | Claude long (26 Dec) |
| Sat 26 Dec | Long | **Claude Code for beginners: your first real project, start to finish** (owner, 4 Dec; replaces the messy-folder MCP video) | see § Long videos, Dec–Jan | CC60 Shorts |
| **Tue 29 Dec** | Tools #4 | Ruff: lint a big repo in milliseconds (Rust inside Python) | `ruff check` vs flake8 on the same repo; wall time | uv long |
| (Fri 1 Jan) | CC60 #6 | MCP in one command (`claude mcp add`) | add a ready-made MCP server, use it in the next prompt | MCP long |

Totals for December: 4 CC60 (#2–#5) + 4 Tools Shorts = 8 new Shorts, plus up to 3 optional extras.

Swap pool if a demo doesn't give an honest, striking number: CC60: Claude Code vs VS Code (keyword competition
28/100), `/compact` vs `/clear`, custom slash commands, running Claude headless (`claude -p`) in a script. Logged and ready: skills vs house rules (weather-app, 1–2/5 → 5/5 rules, skill loaded unprompted; `videos/2026-12-03/short-cc60-skill/`).
Tools: free-threaded Python (no GIL) on a real build, Pydantic v2 speed, a SQLite or DuckDB MCP server in 20
lines, `uv tool run` one-off CLIs.

## Long videos, Dec–Jan (owner's order, 4 Dec)

| Date | Long | Real demo / numbers | Status |
|---|---|---|---|
| Sat 19 Dec | Your First Data Analysis Project in Python (UPI data) | NPCI monthly feed, plain Python → pandas | ✅ scheduled `n_jcvUSstuc` |
| **Sat 26 Dec** | **Claude Code for beginners: your first real project, start to finish** | build a small app with Claude Code (e.g. the UPI analysis as a CLI): `CLAUDE.md`, a skill, plan mode, a test; logged runs, Claude cost quoted first | next to build |
| Sat 2 Jan | **Polars vs pandas vs DuckDB** (which to learn in 2027) | see below | planned |
| Sat 9 Jan | **Clean messy real-world data in Python** | a public Indian dataset with real mess (missing values, odd dates, duplicates); plain Python, then pandas | planned |
| Sat 16 Jan | **A tiny web dashboard for your data (Streamlit)** | UPI data → interactive chart page in ~40 lines, run with uv | planned |

Parked: "Claude Code cleaned my messy folder (MCP)" (was 26 Dec). Its brief stays in `2026-11-30-pythondecoder-next-set.md`.

**Polars vs pandas vs DuckDB, material ready:** the 1 GB / 17M-row `orders.csv`
(`videos/2026-12-03/short-tools-duckdb/demo/make_data.py`), the race harnesses in `short-tools-duckdb/demo/` and
`short-tools-polars/demo/`, quiet-machine logs (`race-20261203-221149.jsonl`, `race-20261203-220748.jsonl`). To add:
several question types (group-by, join, window, filter+sort, write Parquet), file sizes (100 MB / 1 GB / bigger than
RAM), cold vs warm cache, lines of code, API feel. Race only on a quiet machine; log load + CPU clock per run. Tools
#1 and #3 Shorts link to it.

## Production rules (unchanged, summarised)

- Hook pass first, from the real numbers (`2026-11-29` spec § Hook pass). The owner picks from the top 2.
- Every number on screen comes from a real recorded run, said as "in this run", never called a benchmark.
- CC60 look = CC60 #1 v2: real Claude Code TUI recordings in xterm on the hidden Xvfb display (x11grab at
  2160 px wide, typed through `tmux send-keys`), race split-screen hook, zooms, SFX, light bed, burned captions,
  voice "Harish – Professional" at −15 LUFS, no avatar. Tools Shorts use the same layout with terminal/code
  recordings.
- Lead time: record and render by the Sunday before for Tue, by Wednesday for Fri. Nothing is uploaded,
  scheduled or replied to without the owner's yes.

## Review points

- **Mon 7 Dec**: Studio for CC60 #1/#2: viewed vs swiped away, average % viewed, Shorts-feed share. Note which hook
  mechanisms hold.
- **Mon 14 Dec**: compare the Tools slot against CC60. If Tools Shorts stay under ~10% of CC60 views, make the
  Tuesday slot agent-adjacent (MCP servers, Python + Claude) rather than pure Python.

## Progress log

- **3 Dec:** CC60 #2 uploaded and scheduled (`videos/2026-12-03/short-cc60-context/`). Lessons for every CC60:
  log the runs before the hook (the planned claim can fail), quote Claude run costs per scenario and re-quote before
  extra runs (spend $2.27 against a $1.90 quote), agy QA on each render, finish the Studio draft over CDP. Recipe:
  `../video-editor/docs/TECH_TUTORIALS.md` → "Shorts".
- **3 Dec:** Tools #1 DuckDB built (`videos/2026-12-03/short-tools-duckdb/`, Tue 8 Dec) and Tools #2 uv + 3.15 built
  (`videos/2026-12-03/short-tools-uv-python/`, Tue 15 Dec: 3.15 13% less time on one script, 4 s install, `--isolated`
  gotcha). Both agy-QA'd, not uploaded.
- **TODO after Sat 5 Dec 18:30:** set the Related video of CC60 #1 and #2 to the MCP video (`R6XMc_unOYA`).
