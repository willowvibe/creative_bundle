# Python Decoder (@pythondecoder101): Shorts series plan

> **Superseded for Shorts from 3 Dec 2026:** calendar now in `2026-12-03-pythondecoder-december-shorts.md` (2 a week: Tue tools/data, Fri Claude Code). MCP long moved to Sat 5 Dec, uv to Sat 12 Dec.

*2026-11-29. Status (30 Nov): approved by the owner. Decoded #1 is scheduled (`X12xq_1j7nI`, 30 Nov 18:30,
playlist "Python, decoded" created, related video = the 3.15 video). For CC60 #1 the demo project is built
(`videos/2026-11-30/short-cc60-claude-md/demo/weather-app/`: 2 tests fail without `WEATHER_OFFLINE=1`, 3 pass with it).
The `claude -p` runs, the script and the voice are not done yet. Follows
`2026-11-24-pythondecoder-channel-first-3-videos.md` and the vidIQ growth report of 29 Nov 2026.*

## Why new series

The growth report found the channel's best entry point is Shorts (Bite-sized challenge Ep-1 is the most-viewed video;
Ep-2 kept 54% to the end), but YouTube barely recommends the channel. The owner asked for a *different* series than the
2023 challenges, picked from current demand. vidIQ outliers (Shorts, last 3 months, channels under 100K subs) and
rising keywords, 29 Nov 2026:

| Signal | Evidence |
|---|---|
| Claude Code Shorts break out on small channels | "Claude Code vs Codex" 44.9K views (3.3K subs, 115×); "Don't Waste Money On Claude Code Context" 264K (59×); "I Built These 3 Apps With Claude Code" 134K (176×); "5 Claude Code Skills…" 51K |
| Claude Code search demand | "claude code tutorial" ~1.5M/mo (India top market, 18%); "boris claude code" +686% this month |
| Python news / why-explainer Shorts work | Coding Together (6.7K subs): "What's Coming in Python 3.16?" 95.5K (54×), "How Can Python Run Rust Code?" 45.5K, "Python 3.15 is out? What's New?" 29.7K |

## The series

### 1. Claude Code in 60s (2 a week)

One practical Claude Code tip per Short, 35–55 s, real screen recordings from the owner's own setup (skills, hooks,
MCP, subagents, memory are in daily use: that is the edge over hype/listicle channels). The working result is on
screen in the first 2 s, then how. Links to the MCP long video until a Claude Code long video exists. (The long videos keep the avatar.)

Backlog: CLAUDE.md (make Claude remember your project) · `/clear` + subagents (stop burning context) · your first
skill · a hook that blocks committing secrets · MCP in one command · plan mode before big changes · Claude Code vs
VS Code (low-competition keyword, 28/100).

### 2. Python, decoded (1 a week)

"What changed / why does Python…" explainers, 40–60 s, before/after demo, every number from a real run (same rule as
the long videos). Reuse long-video footage where it exists.

Backlog: lazy imports (3.15) · frozendict (3.15) · free-threaded Python / no GIL (demo on a real free-threaded build
first) · t-strings · Rust inside Python (uv, Ruff, Pydantic) · what's coming in 3.16 (only what is in the 3.16 alphas
or accepted PEPs).

### 3. Long-video cut-downs

The day after each long video goes public, its strongest ~40 s as a Short linking back to it.

## Calendar (18:30 IST)

| Date | Series | Short | Source |
|---|---|---|---|
| Mon 30 Nov | Decoded #1 | Python 3.15 made my script start 4× faster (355 → 87 ms) | 3.15 video, lazy-imports section · scheduled `X12xq_1j7nI` |
| Wed 2 Dec | CC60 #1 | CLAUDE.md: make Claude remember your project | new recording · scheduled `gXimK1YgOB4` |
| Thu 3 Dec | Decoded #2 | frozendict: Python finally has an immutable dict | 3.15 video 1:33–2:10 |
| Fri 4 Dec | CC60 #2 | Stop burning context: /clear and subagents | new recording |
| Sat 5 Dec | Long | uv (https://youtu.be/_kHwgFG5Ce8) | scheduled |
| Sun 6 Dec | Cut-down | pip 19 s vs uv 0.05 s | uv video 0:04–0:38 |
| Tue 8 Dec | CC60 #3 | Your first Claude Code skill in 60 s | new recording |
| Wed 9 Dec | Decoded #3 | Python without the GIL: what actually changes | new demo |
| Thu 10 Dec | CC60 #4 | A hook that stops Claude committing secrets | new recording |
| Sat 12 Dec | Long | MCP (https://youtu.be/R6XMc_unOYA) | scheduled |
| Sun 13 Dec | Cut-down | Claude answers from my database, and can't delete anything | MCP video 3:32–5:37 |

14–27 Dec (data-analysis and Claude Code file-automation longs, uv-versions and max/min-index Shorts):
`2026-11-30-pythondecoder-next-set.md`.

## Format rules

- 1080×1920, 30 fps, ≤ 60 s. Narration −15 LUFS, same voice ("Harish – Professional") as the long videos.
- **No avatar on Shorts** (owner, 2026-11-29): the screen is the star. Layout: headline strip on top (0–400 px),
  zoomed code/terminal in the middle (~1.4×, 400–1440 px), captions burned in below it (short phrases, Python-yellow
  key words) because most Shorts are watched muted. Keep the bottom ~300 px free: YouTube's Shorts UI covers it.
- First frame = the result (a timing, a working output), not a title card. No channel intro on Shorts.
- Title: statement + number ("Python 3.15 made startup 4× faster"); series name goes in the description and playlist,
  not the title. Link the related long video in Studio's "Related video" field.
- Playlists "Claude Code in 60s" and "Python, decoded" (create on first upload). Keep "Bite-size challenges" as is.
- Shorts cut from long videos: copy `videos/2026-11-29/short-lazy-imports/make_short.py` (ffmpeg trim/concat →
  crop and scale the code region to about 1.4× → headline PNG → ASS captions from the long video's `words.json` →
  end card → loudnorm −15). Run it with `uv run --with pillow python make_short.py`. Set `SEGMENTS`, `CODE_CROP`
  and the headline text, and make the crop tall enough that the result line isn't clipped.
- Upload: the browser lane plus manual Studio steps (schedule, playlist, captions, related video). Checklist:
  `social-engine/.claude/skills/social-publish/SKILL.md`.
- AI disclosure: same rule as the long videos (`synthetic_media: false`, see `brand/python-decoder/README.md`).

## Hook pass (every Short, before the script; owner, 30 Nov)

The first 1–3 s decide the Short, so the hook is written first, from the real numbers, never bolted on afterwards.
The tools and their jobs:

| Step | Tool | Output |
|---|---|---|
| 1. Raw material | the real runs (logs, recordings) | the most surprising true number(s): time, tokens, cost, tool calls |
| 2. Demand wording | vidIQ `keyword_research` (+ `outliers`, Shorts, last 3 months) | the words people search and click (e.g. "claude code tokens" ~604K/mo, competition 31) |
| 3. Candidates | `social-media-skills:hook-writer` | 6–8 hooks, each with a different mechanism (question, stakes/mistake, contrarian, specificity, transformation, identity) |
| 4. Score | hook-writer rubric: gap, specificity, truth, fit, voice, pull (truth and pull are pass/fail) | top 2, recommend 1 |
| 5. Three channels | — | the spoken line + on-screen text + first frame, all saying the same thing; must work muted |
| 6. Title | vidIQ `score_title` (it scores almost everything 89–95, so use it only as a floor) | title that carries the hook's promise + `#shorts` |
| 7. Learn | Studio "viewed vs swiped away" per Short | keep the mechanisms that hold, note them here |

Rules: the hook is a promise the Short pays off **on screen** (if the hook says "60% fewer tokens", a token number is
shown). Lead with the viewer's gain (faster, cheaper, fewer tokens), not the feature name. No "in this video", no greeting.
Spoken hook ≤ ~2.5 s.

## How to judge it

After week 1 (check 7 Dec): share of views from the Shorts feed, viewed-vs-swiped-away rate, and average % viewed
(the report's bar for an ad-ready video is 35–40%+). Keep the series whose Shorts hold viewers; drop or rework the
other at the 2-week mark (14 Dec).
