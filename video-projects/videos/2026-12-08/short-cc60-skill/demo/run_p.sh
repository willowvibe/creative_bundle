#!/usr/bin/env bash
# CC60 #3 logged runs: does a project SKILL.md change what Claude Code writes, unprompted?
#   A  no skill   -> same task
#   B  with skill -> same task
# Each run works on a fresh copy of pricing-app in a scratch folder.
# Output: runs/<scenario>.jsonl (stream-json). Summarise with summarise.py.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUNS="$HERE/../runs"; mkdir -p "$RUNS"
WORK="${WORK:?set WORK to an empty scratch dir}"

TASK="Add a function apply_discount(total, percent) to src/pricing/discount.py that returns the total after a percentage discount, and add a test for it in tests/test_discount.py. Then run the tests, and print the result of apply_discount(19.99, 15) so I can see the exact number."
FLAGS=(--setting-sources project --strict-mcp-config --output-format stream-json --verbose
       --allowedTools "Bash Read Glob Grep Edit Write")

fresh() { rm -rf "$WORK/$1"; cp -r "$HERE/pricing-app" "$WORK/$1"; rm -rf "$WORK/$1/.venv"; }

run_case() {  # $1 scenario, $2 with_skill|without_skill
  fresh "$1"; cd "$WORK/$1"
  if [ "$2" = "without_skill" ]; then rm -rf .claude; fi
  claude -p "$TASK" "${FLAGS[@]}" > "$RUNS/$1.jsonl"
}

case "${1:-all}" in
  A) run_case A without_skill ;;
  B) run_case B with_skill ;;
  A2) run_case A2 without_skill ;;
  B2) run_case B2 with_skill ;;
  all) run_case A without_skill; run_case B with_skill ;;
  pair2) run_case A2 without_skill; run_case B2 with_skill ;;
esac
