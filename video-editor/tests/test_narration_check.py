"""Tests for the explainer narration second read (Sarvam HTTP is mocked)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from video_editor_pipelines.explainer_script import load_explainer_script

from scripts.narration_check import (
    MODEL,
    check_script,
    collect_sentences,
    extract_json_array,
    split_sentences,
)

SCRIPT = """\
---
title: Test explainer
---
## Scene 1 — The number
visual: typographic
layout: big_stat
headline: $32B
narration: |
  Thirty-two billion dollars. That's what Google paid!
  Wiz is five years old?

## Scene 2 — The racks
visual: still
image: two black server racks in a cream data centre
narration: |
  Swiggy takes a commission. GST adds to it.
"""


def _write_script(tmp_path: Path) -> Path:
    path = tmp_path / "script.md"
    path.write_text(SCRIPT, encoding="utf-8")
    return path


def test_split_sentences_on_marks_and_newlines() -> None:
    assert split_sentences("One. Two? Three!\nFour") == ["One.", "Two?", "Three!", "Four"]
    assert split_sentences("  \n\nFirst line\nSecond line.  ") == ["First line", "Second line."]


def test_collect_sentences_uses_scene_number_and_order(tmp_path: Path) -> None:
    sentences = collect_sentences(load_explainer_script(_write_script(tmp_path)))

    assert [sentence.id for sentence in sentences] == [
        "s1.1",
        "s1.2",
        "s1.3",
        "s2.1",
        "s2.2",
    ]
    assert sentences[0].scene == "Scene 1 — The number"
    assert sentences[0].text == "Thirty-two billion dollars."
    assert sentences[3].scene == "Scene 2 — The racks"


def test_extract_json_array_from_fenced_chatty_reply() -> None:
    reply = (
        "Sure, here is the review:\n"
        "```json\n"
        '[{"id": "s1.1", "problem": "bookish", "rewrite": "Keep it simple."}]\n'
        "```\n"
        "Hope that helps."
    )

    assert extract_json_array(reply) == [
        {"id": "s1.1", "problem": "bookish", "rewrite": "Keep it simple."}
    ]
    assert extract_json_array("Nothing to flag: []") == []


def test_extract_json_array_rejects_a_reply_without_an_array() -> None:
    with pytest.raises(ValueError, match="no JSON array"):
        extract_json_array("I could not review this.")


def test_votes_keep_only_ids_flagged_at_least_min_votes(tmp_path: Path) -> None:
    path = _write_script(tmp_path)
    replies = iter(
        [
            json.dumps(
                [
                    {"id": "s1.1", "problem": "bookish", "rewrite": "A"},
                    {"id": "s1.2", "problem": "clipped", "rewrite": "B"},
                ]
            ),
            json.dumps([{"id": "s1.1", "problem": "translated", "rewrite": "C"}]),
            json.dumps([{"id": "s1.1", "problem": "hard to say", "rewrite": "D"}]),
        ]
    )

    result = check_script(
        path, runs=3, min_votes=2, chat=lambda _messages: next(replies)
    )

    assert [item.id for item in result.flagged] == ["s1.1"]
    assert result.flagged[0].votes == 3
    assert result.flagged[0].problems == "bookish; translated; hard to say"
    assert result.flagged[0].rewrite == "A"


def test_report_and_raw_runs_are_written(tmp_path: Path) -> None:
    path = _write_script(tmp_path)
    reply = (
        "```json\n"
        '[{"id": "s1.1", "problem": "bookish", "rewrite": "Keep it simple."}]\n'
        "```"
    )

    result = check_script(path, runs=2, min_votes=2, chat=lambda _messages: reply)

    review = tmp_path / "review"
    report = (review / "narration_check.md").read_text(encoding="utf-8")
    raw_text = (review / "narration_check.json").read_text(encoding="utf-8")
    raw = json.loads(raw_text)

    assert result.report_path == review / "narration_check.md"
    assert result.raw_path == review / "narration_check.json"
    assert "s1.1" in report
    assert "Thirty-two billion dollars." in report
    assert "bookish" in report
    assert "Keep it simple." in report
    assert "2/2" in report
    assert raw["model"] == MODEL
    assert len(raw["runs"]) == 2
    assert raw["runs"][0]["reply"] == reply
    assert raw["sentences"][0]["id"] == "s1.1"
    assert "test-key" not in raw_text


def test_a_failed_run_is_recorded_and_not_fatal(tmp_path: Path) -> None:
    path = _write_script(tmp_path)

    def failing_chat(_messages: list[dict[str, str]]) -> str:
        raise RuntimeError("network unavailable")

    result = check_script(path, runs=2, min_votes=2, chat=failing_chat)

    raw = json.loads(
        (tmp_path / "review" / "narration_check.json").read_text(encoding="utf-8")
    )
    assert result.flagged == []
    assert [run["error"] for run in raw["runs"]] == [
        "network unavailable",
        "network unavailable",
    ]
