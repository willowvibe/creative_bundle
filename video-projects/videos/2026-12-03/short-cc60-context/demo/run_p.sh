#!/usr/bin/env bash
# CC60 #2 logged runs: does a finished investigation keep costing you on the next, unrelated task?
#   A  investigate (main session reads the log)  -> keep going in the same session -> small task
#   B  same investigation                         -> /clear (fresh session)          -> small task
#   C  investigate through a subagent             -> keep going in the same session -> small task
#   D/E  as A/B, but the investigation cats the whole log into context (a big context)
# Each run works on a fresh copy of weather-app in a scratch folder with no CLAUDE.md above it.
# Output: runs/<scenario>-<step>.jsonl (stream-json). Summarise with summarise.py.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUNS="$HERE/../runs"; mkdir -p "$RUNS"
WORK="${WORK:?set WORK to an empty scratch dir}"

T1="Last night's nightly job failed. Read logs/nightly.log and the code, and tell me why in two sentences."
T1_SUB="Last night's nightly job failed. Use a subagent to read logs/nightly.log and the code, then tell me why in two sentences."
T1_BIG="Last night's nightly job failed. Print the whole of logs/nightly.log with cat (every line, no grep or tail), read all of it, then tell me why in two sentences."
T2="Add a c_to_k(c) helper (Celsius to Kelvin) to src/weather/__init__.py with a test, and run the tests."
FLAGS=(--setting-sources project --strict-mcp-config --output-format stream-json --verbose
       --allowedTools "Bash Read Glob Grep Edit Write Agent Task")

fresh() { rm -rf "$WORK/$1"; cp -r "$HERE/weather-app" "$WORK/$1"; rm -rf "$WORK/$1/.venv"; }
sid() { python3 -I -c 'import json,sys
for l in open(sys.argv[1]):
    d=json.loads(l)
    if d.get("type")=="result": print(d["session_id"])' "$1"; }

run_case() {  # $1 scenario, $2 first prompt, $3 resume|clear
  fresh "$1"; cd "$WORK/$1"
  claude -p "$2" "${FLAGS[@]}" > "$RUNS/$1-t1.jsonl"
  if [ "$3" = resume ]; then
    claude -p "$T2" --resume "$(sid "$RUNS/$1-t1.jsonl")" "${FLAGS[@]}" > "$RUNS/$1-t2.jsonl"
  else
    claude -p "$T2" "${FLAGS[@]}" > "$RUNS/$1-t2.jsonl"
  fi
}

case "${1:-all}" in
  A) run_case A "$T1" resume ;;
  B) run_case B "$T1" clear ;;
  C) run_case C "$T1_SUB" resume ;;
  D) run_case D "$T1_BIG" resume ;;   # big context, keep going
  E) run_case E "$T1_BIG" clear ;;    # big context, /clear
  big) run_case D "$T1_BIG" resume; run_case E "$T1_BIG" clear ;;
  all) run_case A "$T1" resume; run_case B "$T1" clear; run_case C "$T1_SUB" resume ;;
esac
