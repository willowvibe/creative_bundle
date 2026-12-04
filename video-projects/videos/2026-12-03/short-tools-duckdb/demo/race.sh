#!/usr/bin/env bash
# Logged race: warm the page cache once (so every run reads the file from RAM equally), then 3 runs per engine,
# alternating engines. Output: ../runs/race-<date>.jsonl plus machine facts.
set -euo pipefail
cd "$(dirname "$0")"
OUT=../runs/race-$(date +%Y%m%d-%H%M%S).jsonl; mkdir -p ../runs
{ echo "{\"cpu\": \"$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | xargs)\", \"cores\": $(nproc), \"ram_gb\": $(free -g | awk '/Mem:/{print $2}'), \"csv_bytes\": $(stat -c %s data/orders.csv), \"versions\": \"$(.venv/bin/python -c 'import duckdb,pandas,pyarrow,sys;print(f"duckdb {duckdb.__version__}, pandas {pandas.__version__}, pyarrow {pyarrow.__version__}, python {sys.version.split()[0]}")')\"}"; } > "$OUT"
cat data/orders.csv > /dev/null
for i in $(seq 1 "${ROUNDS:-3}"); do for e in ${ENGINES:-pandas pandas_usecols duckdb}; do .venv/bin/python race.py $e | tee -a "$OUT"; done; done
echo "log: $OUT"
