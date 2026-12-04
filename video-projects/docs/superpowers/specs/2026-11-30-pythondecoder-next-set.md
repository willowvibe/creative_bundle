# Python Decoder: next set (14–27 Dec 2026)

> **Superseded for Shorts from 3 Dec 2026:** calendar now in `2026-12-03-pythondecoder-december-shorts.md` (2 a week: Tue tools/data, Fri Claude Code). MCP long moved to Sat 5 Dec, uv to Sat 12 Dec.

*2026-11-30. Draft for the owner. Built from the four vidIQ ideas the owner pasted on 30 Nov, checked against vidIQ
keyword data the same day. Extends the calendar in `2026-11-29-pythondecoder-shorts-series.md`, which ends on 13 Dec.
The 14 Dec Shorts review can still change Shorts cadence; the long-video slots stay weekly (Sat 18:30 IST).*

## What the four ideas become

| Idea (vidIQ) | Format here | Why this format |
|---|---|---|
| First data analysis project from scratch | **Long, Sat 19 Dec** | Biggest demand of the four, and it is Indian demand: "data analyst project" ~211K/mo (IN 100%), "python for data analysis" ~61K/mo (IN 40%), "python project" ~249K/mo (IN 53%). Answers a real comment on Part 1 (data-analyst path, non-IT background). Builds on the file-handling video, the best regular performer (322 views, 1:29 avg view). |
| Automate local files with Claude Code + an MCP server | **Long, Sat 26 Dec** | Rides "how to use claude code" ~2.8M/mo, "claude code tutorial" ~1.5M/mo, "claude code for beginners" ~296K/mo (IN 30%). The exact phrase has no volume, so the title must use the Claude Code wording, not "MCP". Sequel to the MCP video (12 Dec). |
| Manage multiple Python versions with uv | **Short (Decoded #4), Thu 17 Dec** | Too thin for a long: "uv python version" <750/mo. But "uv python" is ~42K/mo and **+43%**, and "python uv install" ~4.9K/mo at low competition (23). A 45 s Short plus a pinned comment on the uv video covers it. |
| Index of max/min in a list | **Short (Bite-sized challenge Ep-5), Wed 16 Dec** | No search demand (<750/mo); its value is the viewer who asked on the max & min Short, and testing whether the 2023 challenge format (most-viewed upload, 409 views) still pulls. One episode only, not a series restart, until the numbers say so. |

## Calendar (18:30 IST, adds to the 13 Dec plan)

| Date | Slot | Working title | Notes |
|---|---|---|---|
| Mon 14 Dec | — | Shorts review (decide CC60 vs Decoded cadence) | vidIQ analytics pull first |
| Wed 16 Dec | Challenge Ep-5 | Find WHERE the max is, not just what it is | answers the viewer's comment |
| Thu 17 Dec | Decoded #4 | Try Python 3.15 without breaking your 3.12 projects | uv, real timings |
| Sat 19 Dec | Long | Your First Data Analysis Project in Python (Beginner, Step by Step) | |
| Sun 20 Dec | Cut-down | strongest ~40 s of the data video | |
| Sat 26 Dec | Long | Claude Code Cleaned My Messy Folder (Python MCP Server) | |
| Sun 27 Dec | Cut-down | strongest ~40 s of the Claude Code video | |

CC60 Shorts keep their twice-weekly slots (Tue/Fri) if they survive the 14 Dec review; their backlog is unchanged.

## Briefs

### Long: first data analysis project (19 Dec)

- Audience: beginners, many from a non-IT background, many in India. Keep the "crystal clear" pace viewers praised
  on the lists video; no jargon before it is shown.
- Dataset (owner, 30 Nov): **monthly UPI volumes** from NPCI's public UPI product statistics (month, transaction
  count, value in ₹ crore). Build the CSV from NPCI's own figures, cite NPCI on screen and in the description, and
  note the date the data was pulled. Every number on screen comes from running the code.
- Arc: open the CSV with plain Python (`csv`, lists, functions: things the channel already taught, linked by card)
  → answer 3 concrete questions (e.g. how much UPI grew over the period, the biggest month, average ticket size =
  value ÷ count) → one simple chart (monthly volume line) → the same answers in pandas
  in a few lines as the "next step" → what to learn next for a data-analyst path.
- Hook: the answer first (the chart and the one surprising finding), then "here is how you build this in 15 minutes".
- Links: file-handling video (`NKB2pA5kC1U`), lists video (`rPsqDTDHlqc`), Part 1 (`PYPYApR2_uA`). Reply to the
  data-analyst comment on Part 1 with the link after publish (owner's yes first).

### Long: Claude Code + MCP file automation (26 Dec)

- Build on the 12 Dec MCP video: a FastMCP server with a few file tools (list, read, move/rename, maybe a dry-run
  mode) scoped to one sandbox folder, run with uv, then Claude Code tidies a messy Downloads-style folder.
- Safety is the story, as in the MCP video: the server can only touch its folder and shows a plan before moving
  anything. Show a refused out-of-folder request on screen.
- Real numbers: files sorted, time taken, tool calls. Long videos keep the avatar.
- Title must lead with Claude Code wording; "MCP" goes second. Run the hook pass on the title/thumbnail.
- Links: MCP video (`R6XMc_unOYA`), file-handling video, uv video (`_kHwgFG5Ce8`).

### Short: uv Python versions (Decoded #4, 17 Dec)

- `uv python install 3.15` → `uv run --python 3.15 script.py` next to 3.12 in the same folder → `.python-version`
  to pin a project. First frame: two terminals, same script, two versions, both working.
- Show the real install time. Related video: the uv long video. Pin a comment on the uv video pointing here.

### Short: index of max/min (Challenge Ep-5, 16 Dec)

- Keep the 2023 challenge look for this one episode (it is the format being tested), screen only, no avatar.
- Content: `nums.index(max(nums))`, then the catch: a duplicate max returns the first position; `enumerate` to get
  all positions. Answer revealed at ~3 s after a "pause and guess" beat.
- Related video: the max & min Short (`NEryGbqMR1E`). Reply to the viewer's comment there with the link
  (owner's yes first). Add to the "Bite-size challenges" playlist.

## Process for each item

Same as the Shorts spec: hook pass first (real numbers → vidIQ wording → hook-writer → owner picks from top 2),
every number from a real run, no upload, schedule, comment reply or privacy change without the owner's yes.
