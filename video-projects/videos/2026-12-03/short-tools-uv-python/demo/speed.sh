#!/usr/bin/env bash
# Alternate 3.12 / 3.15 (both uv python-build-standalone) on bench.py. Logs ../runs/speed-<stamp>.jsonl
set -euo pipefail; cd "$(dirname "$0")"
P12=$(uv python find 3.12.16); P15=$(uv python find 3.15.2)
LOG=../runs/speed-$(date +%Y%m%d-%H%M%S).jsonl
echo "{\"date\":\"$(date -Is)\",\"load\":\"$(cut -d' ' -f1-3 /proc/loadavg)\",\"cpu\":\"$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | xargs)\"}" > $LOG
for i in $(seq 1 ${PAIRS:-10}); do
  $P12 -I bench.py ${ROUNDS:-3} ${SCALE:-1} >> $LOG
  $P15 -I bench.py ${ROUNDS:-3} ${SCALE:-1} >> $LOG
done
cat $LOG
