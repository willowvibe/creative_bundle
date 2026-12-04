#!/usr/bin/env bash
# Record one real Claude Code TUI take on the hidden Xvfb display (same rig as CC60 #1 v2).
#   xterm (DejaVu Sans Mono 28) on :77 (2160x2080) attached to tmux -L cc2, ffmpeg x11grab, keys via tmux send-keys.
# Usage: WORK=<scratch dir> rec_take.sh D|E
#   D  big investigation -> keep going -> small task -> /context
#   E  big investigation -> /clear     -> small task -> /context
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/../rec"; mkdir -p "$OUT"
WORK="${WORK:?set WORK}"; TAKE="${1:?D or E}"
export DISPLAY=:77
S=cc2; T="$S:0"

T1_BIG="Last night's nightly job failed. Print the whole of logs/nightly.log with cat (every line, no grep or tail), read all of it, then tell me why in two sentences."
T2="Add a c_to_k(c) helper (Celsius to Kelvin) to src/weather/__init__.py with a test, and run the tests."

rm -rf "$WORK/rec-$TAKE"; cp -r "$HERE/weather-app" "$WORK/rec-$TAKE"; rm -rf "$WORK/rec-$TAKE/.venv"
tmux -L $S kill-server 2>/dev/null || true
tmux -L $S new-session -d -s $S -x 120 -y 52 -c "$WORK/rec-$TAKE"
xterm -fa "DejaVu Sans Mono" -fs 28 -bg "#1e1e2e" -fg "#e6e6e6" -geometry 120x52+0+0 \
      -e tmux -L $S attach -t $S &
XT=$!
sleep 2

type_line() { tmux -L $S send-keys -t "$T" -l "$1"; sleep 0.4; tmux -L $S send-keys -t "$T" Enter; }
# Wait until Claude is idle: the pane stops changing for $1 seconds (max 240 s).
wait_idle() {
  local quiet="${1:-6}" last="" same=0 i=0
  while (( i < 240 )); do
    cur="$(tmux -L $S capture-pane -p -t "$T" | md5sum)"
    if [[ "$cur" == "$last" ]]; then same=$((same+1)); else same=0; last="$cur"; fi
    (( same >= quiet )) && return 0
    sleep 1; i=$((i+1))
  done
}

ffmpeg -y -loglevel error -f x11grab -framerate 30 -video_size 2160x2080 -i :77 \
       -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p "$OUT/take$TAKE.mkv" &
FF=$!
sleep 1

type_line "claude --setting-sources project --strict-mcp-config --allowedTools 'Bash Read Glob Grep Edit Write'"
wait_idle 4
type_line "$T1_BIG";  wait_idle 8
if [[ "$TAKE" == E ]]; then type_line "/clear"; wait_idle 3; fi
type_line "$T2";      wait_idle 8
type_line "/context"; wait_idle 4
sleep 2
tmux -L $S capture-pane -p -t "$T" -S -200 > "$OUT/take$TAKE.txt"
kill -INT $FF; wait $FF 2>/dev/null || true
type_line "/exit"; sleep 2
kill $XT 2>/dev/null || true
tmux -L $S kill-server 2>/dev/null || true
echo "recorded $OUT/take$TAKE.mkv"
