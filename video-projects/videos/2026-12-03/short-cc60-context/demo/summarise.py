"""Summarise the CC60 #2 logged runs (runs/<scenario>-<step>.jsonl from run_p.sh).

Per file: context size when the step starts (input + cache read + cache write of the first model call),
tokens processed over the step, tool calls, wall time and API-equivalent cost.
Run: python3 -I summarise.py
"""
import json
import sys
from pathlib import Path

RUNS = Path(__file__).resolve().parent.parent / "runs"


def summarise(path: Path) -> dict:
    first_ctx = None
    processed = tools = 0
    seen = set()
    result = {}
    for line in path.read_text().splitlines():
        d = json.loads(line)
        if d.get("type") == "assistant" and not d.get("parent_tool_use_id"):
            msg = d["message"]
            u = msg.get("usage", {})
            ctx = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
            if msg["id"] not in seen:  # one API call can stream as several messages
                seen.add(msg["id"])
                processed += ctx
                if first_ctx is None:
                    first_ctx = ctx
            tools += sum(1 for c in msg.get("content", []) if c.get("type") == "tool_use")
        elif d.get("type") == "result":
            result = d
    return {
        "file": path.name,
        "ctx_at_start": first_ctx,
        "main_tokens_processed": processed,
        "main_tool_calls": tools,
        "seconds": round(result.get("duration_ms", 0) / 1000, 1),
        "cost_usd": round(result.get("total_cost_usd", 0), 4),
    }


if __name__ == "__main__":
    files = sorted(RUNS.glob("*.jsonl"))
    if not files:
        sys.exit("no runs yet")
    rows = [summarise(f) for f in files]
    keys = list(rows[0])
    print(" | ".join(keys))
    for r in rows:
        print(" | ".join(str(r[k]) for k in keys))
