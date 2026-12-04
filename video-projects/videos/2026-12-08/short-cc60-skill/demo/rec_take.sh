#!/usr/bin/env bash
# Record one real Claude Code TUI take on the hidden Xvfb display :77 (2160x2080),
# same rig as CC60 #1 v2 / CC60 #2.
#   xterm (DejaVu Sans Mono 28) attached to tmux -L cc3, ffmpeg x11grab, keys via tmux send-keys.
# Usage: WORK=<scratch dir> rec_take.sh A|B
#   A  no skill: same task, plain prompt
#   B  with skill: the Skill tool fires by itself, no mention of the skill in the prompt
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/../rec"; mkdir -p "$OUT"
WORK="${WORK:?set WORK}"; TAKE="${1:?A or B}"
export DISPLAY=:77
S=cc3; T="$S:0"

TASK="Add a function apply_discount(total, percent) to src/pricing/discount.py that returns the total after a percentage discount, and add a test for it in tests/test_discount.py. Then run the tests, and print the result of apply_discount(19.99, 15) so I can see the exact number."

rm -rf "$WORK/rec-$TAKE"; cp -r "$HERE/pricing-app" "$WORK/rec-$TAKE"; rm -rf "$WORK/rec-$TAKE/.venv"
if [ "$TAKE" = "A" ]; then rm -rf "$WORK/rec-$TAKE/.claude"; fi
tmux -L $S kill-server 2>/dev/null || true
tmux -L $S new-session -d -s $S -x 120 -y 52 -c "$WORK/rec-$TAKE"
xterm -fa "DejaVu Sans Mono" -fs 28 -bg "#1e1e2e" -fg "#e6e6e6" -geometry 120x52+0+0 \
      -e tmux -L $S attach -t $S &
XT=$!
sleep 2

type_line() { tmux -L $S send-keys -t "$T" -l "$1"; sleep 0.4; tmux -L $S send-keys -t "$T" Enter; }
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
type_line "$TASK"; wait_idle 8
sleep 2
tmux -L $S capture-pane -p -t "$T" -S -200 > "$OUT/take$TAKE.txt"
kill -INT $FF; wait $FF 2>/dev/null || true
type_line "/exit"; sleep 2
kill $XT 2>/dev/null || true
tmux -L $S kill-server 2>/dev/null || true
echo "recorded $OUT/take$TAKE.mkv"
