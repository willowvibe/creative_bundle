#!/usr/bin/env bash
# Answer "1. Yes" to each permission prompt until Claude finishes the turn (bottom of screen shows "· done" and the ❯ prompt).
R="$(cd "$(dirname "$0")" && pwd)"; n=0
for i in $(seq 1 80); do
  $R/tui.sh wait 4 >/dev/null
  tail=$(tmux -L ccb capture-pane -p -t ccb:0 | sed -e 's/[[:space:]]*$//' | grep -v '^$' | tail -14)
  if echo "$tail" | grep -q "Do you want to"; then
    n=$((n+1)); echo "prompt $n: $(echo "$tail" | grep "Do you want to" | tail -1 | sed 's/^ *//')"
    sleep 1.5; $R/tui.sh key Enter
  elif echo "$tail" | grep -qE "· done [0-9]"; then echo "turn done after $n prompts"; exit 0
  fi
done; echo "gave up after $n prompts"
