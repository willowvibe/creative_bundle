#!/usr/bin/env bash
# Logged runs seq1, par4, seq2, each on a NEW repo dir under $WORK (nothing is deleted).
# Logs per run: wall time, docstring count, tests, which files changed.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; RUNS="$HERE/../runs"; WORK="${WORK:?}"
STAMP=$(date +%H%M%S)
for run in seq1 par4 seq2; do
  REPO="$WORK/$run-$STAMP"; python3 "$HERE/make_repo.py" "$REPO"; : > "$RUNS/$run.jsonl"
  s=$(date +%s.%N)
  if [ $run = par4 ]; then "$HERE/loop_parallel.sh" "$REPO" "$RUNS/$run.jsonl" > /dev/null
  else "$HERE/loop.sh" "$REPO" "$RUNS/$run.jsonl" > /dev/null; fi
  e=$(date +%s.%N)
  ( cd "$REPO"
    echo "{\"run\": \"$run\", \"wall_s\": $(echo "$e - $s" | bc), \"docstrings\": $(python3 "$HERE/count_docstrings.py" .), \"tests\": \"$(python3 -m pytest -q 2>&1 | tail -1)\", \"changed_files\": $(git diff --name-only | wc -l), \"outside_shop\": $(git diff --name-only | grep -vc '^shop/' || true), \"lines_added\": $(git diff --numstat | awk '{a+=$1} END{print a}'), \"lines_removed\": $(git diff --numstat | awk '{r+=$2} END{print r}')}"
    git diff > "$RUNS/$run.diff" ) | tee "$RUNS/$run.summary.json"
done
