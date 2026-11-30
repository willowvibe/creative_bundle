"""Blind Sarvam second read for ``ve explain`` narration.

``dialogue_check.py`` in drama-studio reviews a drama episode's ``shots.json``.
This is the explainer adapter: it reads a ``script.md``, splits every scene's
narration into sentences, and asks Sarvam to review them as a native Telugu
voice-over writer would hear them before the voice is bought.

    uv run python scripts/narration_check.py path/to/script.md

The API key comes from ``SARVAM_API`` or the repo-root ``.env``; it is never
printed. A run that fails is recorded in the JSON and does not stop the check.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from video_editor_pipelines.explainer_script import (
    ExplainerScript,
    ScriptError,
    load_explainer_script,
)

API_URL = "https://api.sarvam.ai/v1/chat/completions"
MODEL = "sarvam-105b-conversations"
MAX_TOKENS = 8000
TIMEOUT_SECONDS = 120.0
ROOT = Path(__file__).resolve().parents[1]
REVIEW_DIRNAME = "review"
REPORT_NAME = "narration_check.md"
RAW_NAME = "narration_check.json"

SYSTEM_PROMPT = (
    "You are a senior Telugu YouTube explainer voice-over writer and a native speaker "
    "of Telugu from Andhra Pradesh or Telangana. You review each sentence as a viewer "
    "hears it in a food-economics explainer. Flag only lines that sound bookish, "
    "translated from English, clipped or incomplete, hard to say aloud, or that read "
    "numbers unnaturally. Keep English brand names and terms people really say "
    "(for example Swiggy, GST, commission) unflagged. Do not flag mere preference. "
    'Return ONLY a JSON array like [{"id": "s5.2", "problem": "...", '
    '"rewrite": "..."}], or [] if no line needs a rewrite.'
)

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.?!])\s+|\r?\n+")


@dataclass(frozen=True)
class Sentence:
    """One spoken sentence with the id and scene the reviewer sees."""

    id: str
    scene: str
    text: str


@dataclass(frozen=True)
class Flagged:
    """A sentence kept after the vote, and its one rewrite."""

    id: str
    scene: str
    original: str
    votes: int
    problems: str
    rewrite: str


@dataclass
class CheckResult:
    """Everything the check produced, for the report and the summary."""

    sentences: list[Sentence]
    flagged: list[Flagged]
    runs: list[dict[str, object]] = field(default_factory=list)
    report_path: Path | None = None
    raw_path: Path | None = None


Chat = Callable[[list[dict[str, str]]], str]


def split_sentences(text: str) -> list[str]:
    """Split narration on ``. ? !`` and newlines, dropping empty pieces."""
    return [piece.strip() for piece in _SENTENCE_SPLIT_RE.split(text) if piece.strip()]


def collect_sentences(script: ExplainerScript) -> list[Sentence]:
    """Every scene's narration as ordered sentences, with ``s<scene>.<line>`` ids."""
    sentences: list[Sentence] = []
    for scene_number, scene in enumerate(script.scenes, start=1):
        for sentence_number, text in enumerate(split_sentences(scene.narration), start=1):
            sentences.append(
                Sentence(
                    id=f"s{scene_number}.{sentence_number}",
                    scene=scene.title,
                    text=text,
                )
            )
    return sentences


def extract_json_array(reply: str) -> list[dict[str, object]]:
    """Return the first JSON array in ``reply``, fenced and chatty replies included."""
    decoder = json.JSONDecoder()
    for index, character in enumerate(reply):
        if character != "[":
            continue
        try:
            value, _ = decoder.raw_decode(reply, index)
        except json.JSONDecodeError:
            continue
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
    raise ValueError("reply contains no JSON array")


def build_messages(sentences: list[Sentence]) -> list[dict[str, str]]:
    """The chat payload: every sentence in order, with its id and scene title."""
    lines = [
        "Review these narration sentences in order. Each has an id, a scene title and text.",
        "",
    ]
    for sentence in sentences:
        lines.extend(
            [
                f"id: {sentence.id}",
                f"scene: {sentence.scene}",
                f"text: {sentence.text}",
                "",
            ]
        )
    lines.append("Return only the JSON array, or [] if nothing needs a rewrite.")
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "\n".join(lines)},
    ]


def load_api_key() -> str:
    """``SARVAM_API`` from the environment, else the repo-root ``.env``."""
    value = os.environ.get("SARVAM_API", "").strip()
    if value:
        return value
    env_path = ROOT / ".env"
    if env_path.is_file():
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export ") :].lstrip()
            name, separator, raw_value = line.partition("=")
            if separator and name.strip() == "SARVAM_API":
                key = raw_value.strip()
                if len(key) >= 2 and key[0] == key[-1] and key[0] in {'"', "'"}:
                    key = key[1:-1]
                if key:
                    return key
    raise RuntimeError("SARVAM_API is not set in the environment or the repo-root .env")


def call_sarvam(api_key: str, messages: list[dict[str, str]]) -> str:
    """POST one chat completion and return the message content."""
    payload = json.dumps(
        {"model": MODEL, "messages": messages, "max_tokens": MAX_TOKENS}
    ).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        data = json.loads(response.read().decode("utf-8"))
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("Sarvam returned no choices")
    content = (choices[0].get("message") or {}).get("content")
    if not isinstance(content, str):
        raise RuntimeError("Sarvam response has no message content")
    return content


def _normalise_flags(entries: list[dict[str, object]]) -> list[dict[str, str]]:
    """Keep only usable id/problem/rewrite flags from one run."""
    flags: list[dict[str, str]] = []
    for entry in entries:
        sentence_id = str(entry.get("id") or "").strip()
        if not sentence_id:
            continue
        flags.append(
            {
                "id": sentence_id,
                "problem": str(entry.get("problem") or "").strip(),
                "rewrite": str(entry.get("rewrite") or "").strip(),
            }
        )
    return flags


def _unique_join(values: list[str]) -> str:
    """Join non-empty values once each, preserving first-seen order."""
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        if value and value not in seen:
            seen.add(value)
            ordered.append(value)
    return "; ".join(ordered)


def check_script(
    script_path: Path | str,
    *,
    runs: int = 3,
    min_votes: int = 2,
    api_key: str | None = None,
    chat: Chat | None = None,
) -> CheckResult:
    """Run the blind Sarvam read and write the review files next to the script.

    ``chat`` is injectable so tests can answer without HTTP; when omitted the
    real Sarvam endpoint is called with ``SARVAM_API``.
    """
    if runs < 1:
        raise ValueError("runs must be at least 1")
    if min_votes < 1:
        raise ValueError("min_votes must be at least 1")

    path = Path(script_path)
    script = load_explainer_script(path)
    sentences = collect_sentences(script)
    messages = build_messages(sentences)
    known_ids = {sentence.id for sentence in sentences}

    if chat is None:
        key = api_key or load_api_key()
        chat = lambda payload: call_sarvam(key, payload)  # noqa: E731

    votes: dict[str, int] = {}
    problems: dict[str, list[str]] = {}
    rewrites: dict[str, list[str]] = {}
    raw_runs: list[dict[str, object]] = []

    for run_number in range(1, runs + 1):
        try:
            reply = chat(messages)
        except Exception as exc:  # noqa: BLE001 - a failed run must not be fatal
            raw_runs.append({"run": run_number, "error": str(exc)})
            continue
        try:
            flags = _normalise_flags(extract_json_array(reply))
        except ValueError as exc:
            raw_runs.append({"run": run_number, "reply": reply, "error": str(exc)})
            continue

        raw_runs.append({"run": run_number, "reply": reply, "flagged": flags})
        seen_this_run: set[str] = set()
        for flag in flags:
            sentence_id = flag["id"]
            if sentence_id not in known_ids or sentence_id in seen_this_run:
                continue
            seen_this_run.add(sentence_id)
            votes[sentence_id] = votes.get(sentence_id, 0) + 1
            if flag["problem"]:
                problems.setdefault(sentence_id, []).append(flag["problem"])
            if flag["rewrite"]:
                rewrites.setdefault(sentence_id, []).append(flag["rewrite"])

    flagged: list[Flagged] = []
    for sentence in sentences:
        count = votes.get(sentence.id, 0)
        if count < min_votes:
            continue
        flagged.append(
            Flagged(
                id=sentence.id,
                scene=sentence.scene,
                original=sentence.text,
                votes=count,
                problems=_unique_join(problems.get(sentence.id, [])),
                rewrite=(rewrites.get(sentence.id) or [""])[0],
            )
        )

    review_dir = path.parent / REVIEW_DIRNAME
    review_dir.mkdir(parents=True, exist_ok=True)
    report_path = review_dir / REPORT_NAME
    raw_path = review_dir / RAW_NAME
    report_path.write_text(
        _render_report(path, flagged, len(sentences), runs, min_votes), encoding="utf-8"
    )
    raw_path.write_text(
        json.dumps(
            {
                "script": str(path),
                "api_url": API_URL,
                "model": MODEL,
                "max_tokens": MAX_TOKENS,
                "runs_requested": runs,
                "min_votes": min_votes,
                "sentences": [
                    {"id": sentence.id, "scene": sentence.scene, "text": sentence.text}
                    for sentence in sentences
                ],
                "flagged": [
                    {
                        "id": item.id,
                        "scene": item.scene,
                        "original": item.original,
                        "votes": item.votes,
                        "problems": item.problems,
                        "rewrite": item.rewrite,
                    }
                    for item in flagged
                ],
                "runs": raw_runs,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return CheckResult(
        sentences=sentences,
        flagged=flagged,
        runs=raw_runs,
        report_path=report_path,
        raw_path=raw_path,
    )


def _md_cell(value: str) -> str:
    """Make one Markdown table cell safe."""
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").strip()


def _render_report(
    script_path: Path, flagged: list[Flagged], sentence_count: int, runs: int, min_votes: int
) -> str:
    """The human-readable review table."""
    lines = [
        "# Narration check",
        "",
        f"- Script: `{script_path}`",
        f"- Model: `{MODEL}`",
        f"- Runs: {runs} (a flag is kept when at least {min_votes} runs raise it)",
        f"- Sentences sent: {sentence_count}",
        f"- Flagged: {len(flagged)}",
        "",
        "| id | scene | original | votes | problems | rewrite |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for item in flagged:
        lines.append(
            "| "
            + " | ".join(
                [
                    _md_cell(item.id),
                    _md_cell(item.scene),
                    _md_cell(item.original),
                    _md_cell(f"{item.votes}/{runs}"),
                    _md_cell(item.problems),
                    _md_cell(item.rewrite),
                ]
            )
            + " |"
        )
    if not flagged:
        lines.append("| — | — | — | — | — | — |")
    lines.append("")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Blind Sarvam second read for explainer narration."
    )
    parser.add_argument("script", type=Path, help="the explainer script.md to review")
    parser.add_argument("--runs", type=int, default=3, help="Sarvam reads (default: 3)")
    parser.add_argument(
        "--min-votes", type=int, default=2, help="runs needed to keep a flag (default: 2)"
    )
    args = parser.parse_args(argv)
    if args.runs < 1:
        parser.error("--runs must be at least 1")
    if args.min_votes < 1:
        parser.error("--min-votes must be at least 1")

    try:
        result = check_script(args.script, runs=args.runs, min_votes=args.min_votes)
    except (RuntimeError, ScriptError) as exc:
        print(f"narration_check: {exc}", file=sys.stderr)
        return 2

    print(f"narration_check: {len(result.sentences)} sentences sent, {len(result.flagged)} flagged")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
