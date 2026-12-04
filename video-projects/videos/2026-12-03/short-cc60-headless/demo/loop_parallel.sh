#!/usr/bin/env bash
# Same call as loop.sh, 4 files at a time (xargs -P 4).
set -euo pipefail
REPO="$1"; LOG="$2"; HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO"
ls shop/*.py | grep -v __init__ | xargs -P 4 -I{} "$HERE/loop.sh" "$REPO" "$LOG" {}
