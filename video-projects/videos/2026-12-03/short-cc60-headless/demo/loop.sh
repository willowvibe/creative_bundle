#!/usr/bin/env bash
# The script shown in the Short: Claude Code headless, one call per file.
# usage: loop.sh <repo> <log.jsonl> [files...]   (default: every shop/*.py except __init__)
set -euo pipefail
REPO="$1"; LOG="$2"; shift 2
cd "$REPO"
FILES=("$@"); [ ${#FILES[@]} -eq 0 ] && FILES=($(ls shop/*.py | grep -v __init__))
for f in "${FILES[@]}"; do
  claude -p "Add a one-line docstring to every function in $f. Edit only that file." \
    --model haiku --allowedTools "Read Edit" --output-format json --setting-sources project --strict-mcp-config \
    < /dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); print(json.dumps({'file': '$f', 'cost_usd': d.get('total_cost_usd'), 'duration_s': round(d.get('duration_ms',0)/1000,2), 'turns': d.get('num_turns'), 'is_error': d.get('is_error'), 'model': list((d.get('modelUsage') or {}).keys())}))" | tee -a "$LOG"
done
