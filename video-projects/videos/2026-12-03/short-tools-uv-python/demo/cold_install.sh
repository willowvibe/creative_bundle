#!/usr/bin/env bash
# Cold `uv python install` into empty dirs (no cached download). Logs to ../runs/install-<stamp>.jsonl
set -euo pipefail
cd "$(dirname "$0")"
STAMP=$(date +%Y%m%d-%H%M%S); LOG=../runs/install-$STAMP.jsonl
echo "{\"uv\":\"$(uv --version)\",\"date\":\"$(date -Is)\",\"load\":\"$(cut -d' ' -f1-3 /proc/loadavg)\"}" > "$LOG"
for v in ${VERSIONS:-3.15 3.12}; do
  for i in $(seq 1 ${ROUNDS:-3}); do
    T=$(mktemp -d)
    s=$(date +%s.%N)
    UV_PYTHON_INSTALL_DIR=$T/py UV_PYTHON_CACHE_DIR=$T/cache UV_CACHE_DIR=$T/uvc uv python install "$v" --no-bin 2> $T/err.txt
    e=$(date +%s.%N)
    got=$(ls $T/py | grep cpython | head -1)
    size=$(du -sm $T/py | cut -f1)
    echo "{\"version\":\"$v\",\"try\":$i,\"seconds\":$(echo "$e - $s" | bc),\"installed\":\"$got\",\"size_mb\":$size,\"uv_says\":$(tail -1 $T/err.txt | python3 -c 'import json,sys;print(json.dumps(sys.stdin.read().strip()))')}" >> "$LOG"
    rm -rf "$T"
  done
done
cat "$LOG"
