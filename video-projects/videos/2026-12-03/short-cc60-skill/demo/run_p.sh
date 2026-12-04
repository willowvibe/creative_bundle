#!/usr/bin/env bash
# CC60 #3 logged runs: does one SKILL.md change what Claude Code does, without being asked?
#   A<n>  no skill     -> "Add an f_to_c helper"
#   B<n>  skill copied into .claude/skills/add-helper/ -> same prompt (the prompt never names the skill)
# Each run works on a fresh copy of weather-app in $WORK (no CLAUDE.md or skills above it).
# Output: runs/<id>.jsonl (stream-json) + runs/<id>.score.json from score.py.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUNS="$HERE/../runs"; mkdir -p "$RUNS"
WORK="${WORK:?set WORK to an empty scratch dir}"
PROMPT="Add an f_to_c(f) helper (Fahrenheit to Celsius) to the weather package."
FLAGS=(--setting-sources project --strict-mcp-config --output-format stream-json --verbose
       --allowedTools "Bash Read Glob Grep Edit Write Skill")

run() {  # $1 id (A1, B2 ...)
  local id="$1"; rm -rf "$WORK/$id"; cp -r "$HERE/weather-app" "$WORK/$id"
  if [[ "$id" == B* ]]; then mkdir -p "$WORK/$id/.claude/skills"; cp -r "$HERE/skill/add-helper" "$WORK/$id/.claude/skills/"; fi
  (cd "$WORK/$id" && claude -p "$PROMPT" "${FLAGS[@]}" > "$RUNS/$id.jsonl")
  python3 -I "$HERE/score.py" "$WORK/$id" "$RUNS/$id.jsonl" > "$RUNS/$id.score.json"
  cat "$RUNS/$id.score.json"
}
for id in "$@"; do run "$id"; done
