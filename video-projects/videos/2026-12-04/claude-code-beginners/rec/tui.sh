#!/usr/bin/env bash
# Drive one real Claude Code TUI session on hidden Xvfb :78, recorded with x11grab (1920x1080).
# tui.sh start WORKDIR | type "text" | key K... | wait [quiet_s] | cap [lines] | stop
set -uo pipefail
export DISPLAY=:78; S=ccb; T="$S:0"; R="$(cd "$(dirname "$0")" && pwd)"
case "$1" in
  start)
    tmux -L $S new-session -d -s $S -x 132 -y 38 -c "$2"
    tmux -L $S set -g status off
    xterm -fa "DejaVu Sans Mono" -fs 21 -bg "#1e1e2e" -fg "#e6e6e6" -b 0 -geometry 132x38+0+0 -e tmux -L $S attach -t $S &
    sleep 2
    tmux -L $S send-keys -t "$T" -l "unalias claude 2>/dev/null; export PS1='~/upi-report \$ '; clear"; tmux -L $S send-keys -t "$T" Enter
    sleep 1
    ffmpeg -y -loglevel error -f x11grab -framerate 30 -video_size 1920x1080 -i :78+0,0 \
      -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p "$R/ccb_take.mkv" </dev/null >/dev/null 2>&1 &
    echo $! > "$R/.ffpid"; date +%s.%N > "$R/.t0"; echo started ;;
  type) tmux -L $S send-keys -t "$T" -l -- "$2"; sleep 0.5; tmux -L $S send-keys -t "$T" Enter
        echo "$(python3 -c "import time;print(round(time.time()-float(open('$R/.t0').read()),2))") TYPE $2" >> "$R/events.log" ;;
  key)  shift; tmux -L $S send-keys -t "$T" "$@"
        echo "$(python3 -c "import time;print(round(time.time()-float(open('$R/.t0').read()),2))") KEY $*" >> "$R/events.log" ;;
  wait) q="${2:-6}"; last=""; same=0
        for i in $(seq 1 600); do cur="$(tmux -L $S capture-pane -p -t "$T" | md5sum)"
          if [ "$cur" = "$last" ]; then same=$((same+1)); else same=0; last="$cur"; fi
          [ $same -ge $q ] && break; sleep 1; done; echo "idle after ${i}s" ;;
  cap)  tmux -L $S capture-pane -p -t "$T" -S -"${2:-60}" | sed -e 's/[[:space:]]*$//' | grep -v '^$' | tail -n "${3:-45}" ;;
  shot) ffmpeg -v error -y -f x11grab -video_size 1920x1080 -i :78+0,0 -frames:v 1 "$R/$2.png" && echo "$R/$2.png" ;;
  stop) kill -INT "$(cat "$R/.ffpid")"; sleep 2; tmux -L $S kill-server; for p in $(pgrep -x xterm); do grep -q "ccb" /proc/$p/cmdline && kill $p; done; echo stopped ;;
esac
