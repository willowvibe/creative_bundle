#!/usr/bin/env bash
# Logged race: warm the page cache, then ROUNDS rounds alternating engines. -> ../runs/race-<stamp>.jsonl
set -euo pipefail; cd "$(dirname "$0")"
OUT=../runs/race-$(date +%Y%m%d-%H%M%S).jsonl
echo "{\"cpu\": \"$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | xargs)\", \"cores\": $(nproc), \"csv_bytes\": $(stat -L -c %s data/orders.csv), \"versions\": \"$(.venv/bin/python -c 'import polars,pandas,pyarrow,duckdb,sys;print(f"polars {polars.__version__}, duckdb {duckdb.__version__}, pandas {pandas.__version__}, pyarrow {pyarrow.__version__}, python {sys.version.split()[0]}")')\", \"load\": \"$(cut -d' ' -f1-3 /proc/loadavg)\"}" > "$OUT"
cat data/orders.csv > /dev/null
for i in $(seq 1 "${ROUNDS:-3}"); do for e in ${ENGINES:-pandas polars polars_lazy}; do .venv/bin/python race.py $e | tee -a "$OUT"; done; done
echo "log: $OUT"
