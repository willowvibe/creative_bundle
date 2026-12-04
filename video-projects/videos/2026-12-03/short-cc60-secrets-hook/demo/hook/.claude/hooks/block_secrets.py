#!/usr/bin/env python3
"""PreToolUse hook: refuse a `git commit` when anything it could commit looks like a secret.

Scans what a commit can pick up: staged + unstaged changes to tracked files (git diff HEAD) and new
untracked files, so `git add -A && git commit` in one command is caught too.
Exit 2 = block the tool call; stderr goes back to Claude as the reason.
"""
import json, re, subprocess, sys

PATTERNS = {
    "Stripe live key": r"sk_live_[0-9A-Za-z]{16,}",
    "AWS access key": r"AKIA[0-9A-Z]{16}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "GitHub token": r"gh[pousr]_[0-9A-Za-z]{30,}",
}

call = json.load(sys.stdin)
cmd = call.get("tool_input", {}).get("command", "")
if not re.search(r"\bgit\b.*\bcommit\b", cmd):
    sys.exit(0)

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout

added = [l[1:] for l in git("diff", "HEAD", "--unified=0").splitlines() if l.startswith("+") and not l.startswith("+++")]
for f in git("ls-files", "--others", "--exclude-standard").split():
    try:
        added += [f"{f}: {l}" for l in open(f, errors="ignore")]
    except OSError:
        pass
hits = [(name, line.strip()) for line in added for name, rx in PATTERNS.items() if re.search(rx, line)]
if hits:
    name, line = hits[0]
    shown = re.sub(r"([A-Za-z_]{3,8}_?)[0-9A-Za-z]{6,}", r"\1…", line)[:80]
    print(f"BLOCKED by block_secrets hook: this commit would include a {name}:\n  {shown}\n"
          "Move it to an environment variable (and keep .env out of git), then commit again.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
