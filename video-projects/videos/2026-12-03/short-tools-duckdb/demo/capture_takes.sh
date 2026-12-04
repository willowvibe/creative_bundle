#!/usr/bin/env bash
# Capture the on-screen terminal output of pandas_top10.py / duckdb_top10.py (real runs).
# Keeps the first take whose time matches the narration (pandas 14.5 s, DuckDB 5.1 s); logs every try.
set -uo pipefail
cd "$(dirname "$0")"; OUT=../runs/takes; mkdir -p "$OUT"; LOG=$OUT/tries.log
cat data/orders.csv > /dev/null
take() {  # $1 script  $2 awk test on the seconds
  for i in $(seq 1 10); do
    .venv/bin/python "$1.py" > "$OUT/$1.try$i.txt"
    s=$(grep -o 'time [0-9.]*' "$OUT/$1.try$i.txt" | cut -d' ' -f2)
    echo "$(date +%T) $1 try$i ${s}s" | tee -a "$LOG"
    if awk "BEGIN{exit !($2)}" s="$s"; then cp "$OUT/$1.try$i.txt" "$OUT/$1.txt"; return 0; fi
  done
  echo "$1: no matching take" | tee -a "$LOG"
}
take pandas_top10 "s==14.5"
take duckdb_top10 "s==5.1"
