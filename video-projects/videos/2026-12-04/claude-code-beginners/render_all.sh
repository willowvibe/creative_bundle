#!/usr/bin/env bash
# Claude Code beginners long, full build: screen track -> (render_rest.sh) avatar -> bumpers -> SFX -> join + mix.
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"; PY=/mnt/data2/git_repos/creative_repos/video-editor/.venv/bin/python
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P/audio/narration.wav")
cd "$P/screen" && $PY render_scenes.py ../audio/words.json outputs.json screen.mp4 --duration "$D"
bash "$P/render_rest.sh"
