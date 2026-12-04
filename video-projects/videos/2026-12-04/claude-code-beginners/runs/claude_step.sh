#!/usr/bin/env bash
# usage: claude_step.sh WORKDIR LOGNAME MODE "prompt" [--continue]
# Runs one real Claude Code turn (Sonnet, project settings only, no MCP) and logs stream-json.
set -euo pipefail
W="$1"; NAME="$2"; MODE="$3"; PROMPT="$4"; CONT="${5:-}"
LOG="$(cd "$(dirname "$0")" && pwd)/rehearsal/$NAME.jsonl"
cd "$W"
claude -p $CONT --model sonnet --permission-mode "$MODE" \
  --allowedTools "Read Edit Write Glob Grep Bash(uv:*) Bash(python3:*) Bash(ls:*) Bash(cat:*) Bash(head:*) Bash(git status:*) Bash(git diff:*)" \
  --setting-sources project --strict-mcp-config \
  --output-format stream-json --verbose "$PROMPT" > "$LOG"
python3 - "$LOG" <<'PY'
import json,sys
cost=turns=None; text=""; tools=[]
for l in open(sys.argv[1]):
    try: e=json.loads(l)
    except: continue
    if e.get("type")=="result": cost=e.get("total_cost_usd"); turns=e.get("num_turns"); text=e.get("result","")
    m=e.get("message") if isinstance(e.get("message"),dict) else {}
    for c in m.get("content") or []:
        if isinstance(c,dict) and c.get("type")=="tool_use":
            i=c["input"]; tools.append(c["name"]+":"+str(i.get("command") or i.get("file_path") or "")[:70])
print(f"cost ${cost} turns {turns}"); print("tools:", *tools, sep="\n  "); print("final:", text[:1500])
PY
