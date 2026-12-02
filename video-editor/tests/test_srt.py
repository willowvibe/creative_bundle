"""SubRip sidecar generation (#316)."""

from __future__ import annotations

from video_editor_core.srt import srt_from_words


def test_words_become_numbered_cues_with_timestamps() -> None:
    text = srt_from_words(
        [
            {"text": "Hello", "start": 0.0, "end": 0.4},
            {"text": "world.", "start": 0.5, "end": 1.0},
            {"text": "Next", "start": 2.0, "end": 2.4},
        ]
    )
    assert text.startswith("1\n00:00:00,000 --> 00:00:01,000\nHello world.\n")
    assert "2\n00:00:02,000 --> 00:00:02,400\nNext\n" in text


def test_long_lines_split_on_the_character_budget() -> None:
    words = [
        {"text": "word" * 5, "start": 0.0, "end": 0.5},
        {"text": "word" * 5, "start": 0.6, "end": 1.0},
        {"text": "word" * 5, "start": 1.1, "end": 1.5},
    ]
    text = srt_from_words(words, max_chars=22)
    assert text.count("-->") == 3


def test_display_spelling_wins_over_the_transcript() -> None:
    text = srt_from_words([{"text": "sah-joo", "display": "Saju", "start": 0.0, "end": 0.5}])
    assert "Saju" in text and "sah-joo" not in text


def _cue_rows(text: str) -> list[tuple[str, str, str]]:
    rows = []
    for block in text.strip().split("\n\n"):
        lines = block.splitlines()
        start, end = lines[1].split(" --> ")
        rows.append((start, end, "\n".join(lines[2:])))
    return rows


def test_a_final_single_word_cue_is_merged_into_its_sentence() -> None:
    # At max_chars=42 the greedy splitter puts the final "ఎక్కువ." on its own.
    words = [
        {"text": "ఇంట్లో", "start": 0.0, "end": 0.4},
        {"text": "వంట", "start": 0.4, "end": 0.7},
        {"text": "చేయడం", "start": 0.7, "end": 1.2},
        {"text": "రోజూ", "start": 1.2, "end": 1.5},
        {"text": "మనకి", "start": 1.5, "end": 1.8},
        {"text": "చాలా", "start": 1.8, "end": 2.1},
        {"text": "కష్టం", "start": 2.1, "end": 2.5},
        {"text": "ఎక్కువ.", "start": 2.5, "end": 3.0},
        {"text": "తర్వాత", "start": 3.1, "end": 3.6},
        {"text": "మళ్ళీ", "start": 3.6, "end": 3.9},
        {"text": "చెప్తాను.", "start": 3.9, "end": 4.4},
    ]

    rows = _cue_rows(srt_from_words(words))

    assert [row[2] for row in rows] == [
        "ఇంట్లో వంట చేయడం రోజూ మనకి చాలా కష్టం ఎక్కువ.",
        "తర్వాత మళ్ళీ చెప్తాను.",
    ]
    assert all(len(row[2].split()) > 1 for row in rows), rows
    # Same span as the input, with no cue starting before the previous ends.
    assert rows[0][0] == "00:00:00,000"
    assert rows[-1][1] == "00:00:04,400"
    for (_, end, _), (start, _, _) in zip(rows, rows[1:], strict=False):
        assert end <= start
