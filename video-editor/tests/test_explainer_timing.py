from __future__ import annotations

import re

import pytest
from video_editor_pipelines.explainer_timing import (
    FINAL_TAIL_SECONDS,
    LEAD_IN_SECONDS,
    align_words,
    derive_scene_timings,
    parse_silencedetect,
    per_scene_timings,
    sentence_cuts_check,
    spread_pinned_tail,
)


def spoken(*pairs: tuple[str, float, float]) -> list[dict]:
    return [{"word": word, "start": start, "end": end} for word, start, end in pairs]


def test_align_words_times_the_display_spelling():
    words = align_words(
        ["Sah-joo is four pillars."],
        spoken(("saju", 0.2, 0.5), ("is", 0.5, 0.6), ("four", 0.6, 0.8), ("pillars", 0.8, 1.2)),
    )
    assert [word["word"] for word in words] == ["Sah-joo", "is", "four", "pillars."]
    assert words[0]["start"] == 0.2
    assert words[-1]["end"] == 1.2
    # A word holds until the next one starts, so karaoke has no gaps.
    assert words[1]["end"] == words[2]["start"]


def test_scene_starts_a_lead_in_before_the_first_word():
    narrations = ["One two three.", "Four five six."]
    words = align_words(
        narrations,
        spoken(
            ("one", 0.0, 0.3),
            ("two", 0.3, 0.6),
            ("three", 0.6, 0.9),
            ("four", 2.0, 2.3),
            ("five", 2.3, 2.6),
            ("six", 2.6, 2.9),
        ),
    )
    timings = derive_scene_timings(narrations, words)
    assert timings[1].start == pytest.approx(2.0 - LEAD_IN_SECONDS)
    assert timings[0].end == timings[1].start


def test_final_scene_holds_after_the_last_word():
    narrations = ["Alpha beta."]
    words = align_words(narrations, spoken(("alpha", 0.1, 0.4), ("beta", 0.4, 0.9)))
    timings = derive_scene_timings(narrations, words)
    assert timings[-1].end == pytest.approx(0.9 + FINAL_TAIL_SECONDS)


def test_a_single_word_scene_still_gets_a_minimum_length():
    narrations = ["Alpha beta gamma delta.", "Stop."]
    words = align_words(
        narrations,
        spoken(
            ("alpha", 0.0, 0.3),
            ("beta", 0.3, 0.6),
            ("gamma", 0.6, 0.9),
            ("delta", 0.9, 1.2),
            ("stop", 1.25, 1.3),
        ),
    )
    timings = derive_scene_timings(narrations, words)
    assert timings[1].duration >= 1.2
    # Scenes are contiguous: the first ends where the second begins.
    assert timings[0].end == timings[1].start


def test_a_scene_the_recogniser_dropped_falls_back_to_a_word_count_estimate():
    narrations = ["Alpha beta.", "Gamma delta epsilon zeta eta theta."]
    words = align_words(narrations, spoken(("alpha", 0.0, 0.3), ("beta", 0.3, 0.6)))
    timings = derive_scene_timings(narrations, words)
    assert timings[1].words == []
    assert timings[1].duration == pytest.approx(0.38 * 6)


def test_scene_ids_are_numbered_in_script_order():
    timings = derive_scene_timings(
        ["One.", "Two."],
        align_words(["One.", "Two."], spoken(("one", 0.0, 0.3), ("two", 1.0, 1.3))),
    )
    assert [timing.id for timing in timings] == ["scene_1", "scene_2"]


def test_spread_pinned_tail_gives_the_dropped_tail_real_times():
    words = [
        {"word": "alpha", "start": 0.0, "end": 0.4},
        {"word": "beta", "start": 0.4, "end": 0.8},
        {"word": "gamma", "start": 0.8, "end": 0.8},
        {"word": "delta", "start": 0.8, "end": 0.8},
    ]
    moved = spread_pinned_tail(words, audio_end=3.0)
    assert moved == 2
    assert words[-1]["end"] == pytest.approx(3.0)
    assert words[2]["start"] < words[3]["start"]


def test_align_words_spreads_words_in_an_interior_unmatched_gap():
    rec = spoken(
        ("Only", 5.24, 5.5),
        ("about", 5.52, 5.76),
        ("300", 5.78, 6.28),
        ("kilometers", 6.3, 6.76),
        ("long,", 6.78, 7.0),
    )
    words = align_words(["Only about three hundred kilometres long,"], rec)
    assert [w["word"] for w in words] == [
        "Only",
        "about",
        "three",
        "hundred",
        "kilometres",
        "long,",
    ]
    about = next(w for w in words if w["word"] == "about")
    three = next(w for w in words if w["word"] == "three")
    hundred = next(w for w in words if w["word"] == "hundred")
    assert about["end"] == pytest.approx(5.78)
    assert three["start"] >= 5.78
    assert hundred["start"] > three["start"]
    assert hundred["end"] == pytest.approx(6.30)
    assert all(w["start"] < w["end"] for w in words)


def test_align_words_keeps_starts_ordered_when_a_merged_span_covers_the_gap():
    words = align_words(
        ["Only about three hundred kilometres long,"],
        spoken(
            ("Only", 5.24, 5.5),
            ("about", 5.52, 5.76),
            ("300kilometers", 5.78, 6.76),
            ("long,", 6.78, 7.0),
        ),
    )
    starts = [word["start"] for word in words]
    assert starts == sorted(starts)
    assert all(word["start"] <= word["end"] for word in words)


def test_align_words_starts_the_gap_inside_a_span_that_straddles_it():
    words = align_words(
        ["Only about three hundred kilometres long,"],
        spoken(
            ("Only", 5.24, 5.5),
            ("about300", 5.52, 6.28),
            ("kilometers", 6.3, 6.76),
            ("long,", 6.78, 7.0),
        ),
    )
    about = next(word for word in words if word["word"] == "about")
    three = next(word for word in words if word["word"] == "three")
    hundred = next(word for word in words if word["word"] == "hundred")
    assert about["start"] < about["end"]
    assert three["start"] >= 5.52
    assert three["end"] <= 6.3
    assert hundred["start"] > three["start"]
    assert hundred["end"] <= 6.3
    assert all(word["start"] < word["end"] for word in words)


def test_align_words_interpolates_inside_a_span_that_holds_the_next_word():
    words = align_words(
        ["Only about three hundred kilometres long,"],
        spoken(
            ("Only", 5.24, 5.5),
            ("about300kilometers", 5.52, 6.76),
            ("long,", 6.78, 7.0),
        ),
    )
    starts = [word["start"] for word in words]
    assert all(start < next_start for start, next_start in zip(starts, starts[1:], strict=False))
    for word_text in ("about", "three", "hundred", "kilometres"):
        word = next(word for word in words if word["word"] == word_text)
        assert word["start"] < word["end"]


def test_align_words_spells_digit_script_over_a_recognised_word_gap():
    words = align_words(
        ["in 2024 we saw"],
        spoken(
            ("in", 1.0, 1.2),
            ("twenty", 1.3, 1.6),
            ("twenty", 1.7, 2.0),
            ("four", 2.1, 2.4),
            ("we", 2.5, 2.7),
            ("saw", 2.8, 3.0),
        ),
    )
    assert [w["word"] for w in words] == ["in", "2024", "we", "saw"]
    in_w, digit, we, saw = words
    assert in_w["end"] == pytest.approx(digit["start"])
    assert digit["start"] >= 1.3
    assert digit["end"] == pytest.approx(we["start"])
    assert digit["start"] < digit["end"]
    assert we["start"] == pytest.approx(2.5)
    assert saw["start"] == pytest.approx(2.8)


def test_align_words_is_unchanged_when_every_word_matches():
    words = align_words(
        ["Sah-joo is four pillars."],
        spoken(
            ("saju", 0.2, 0.5),
            ("is", 0.5, 0.6),
            ("four", 0.6, 0.8),
            ("pillars", 0.8, 1.2),
        ),
    )
    assert [w["word"] for w in words] == ["Sah-joo", "is", "four", "pillars."]
    assert words[0]["start"] == 0.2
    assert words[-1]["end"] == 1.2
    assert words[1]["end"] == words[2]["start"]


def test_align_words_keeps_zero_length_when_recogniser_heard_nothing_in_gap():
    words = align_words(
        ["Only about three hundred kilometres long,"],
        spoken(
            ("Only", 5.24, 5.5),
            ("about", 5.52, 5.76),
            ("kilometers", 6.3, 6.76),
            ("long,", 6.78, 7.0),
        ),
    )
    three = next(w for w in words if w["word"] == "three")
    hundred = next(w for w in words if w["word"] == "hundred")
    assert three["start"] == three["end"]
    assert hundred["start"] == hundred["end"]


def test_align_words_keeps_a_standalone_dash_on_the_previous_word():
    # #339: "—" has no letters, so it was dropped and captions read
    # "Earth the Sundarbans." instead of "Earth — the Sundarbans."
    words = align_words(
        ["the Earth — the Sundarbans."],
        spoken(("the", 0.0, 0.2), ("earth", 0.2, 0.6), ("the", 0.8, 0.9), ("sundarbans", 0.9, 1.5)),
    )
    assert [word["word"] for word in words] == ["the", "Earth —", "the", "Sundarbans."]
    assert words[1]["start"] == 0.2
    assert words[2]["start"] == 0.8


def test_align_words_keeps_a_leading_dash_on_the_next_word():
    words = align_words(["— and then"], spoken(("and", 0.1, 0.3), ("then", 0.3, 0.6)))
    assert [word["word"] for word in words] == ["— and", "then"]


def test_align_words_keeps_the_spoken_end_of_each_word():
    words = align_words(
        ["on the east. The north"],
        spoken(
            ("on", 11.6, 11.8),
            ("the", 11.8, 12.0),
            ("east", 12.02, 12.30),
            ("the", 12.52, 12.6),
            ("north", 12.6, 13.0),
        ),
    )
    east = words[2]
    assert east["end"] == 12.52  # karaoke: current until the next word starts
    assert east["spoken_end"] == 12.30


def test_a_cut_after_a_short_pause_leaves_at_least_the_minimum_tail():
    # #345: "east." ends 12.30, the next scene starts speaking 12.52. The old
    # cut sat at the next lead-in (12.40), only 0.10 s after the last word.
    from video_editor_pipelines.explainer_timing import MIN_CUT_TAIL_SECONDS

    words = align_words(
        ["Delhi on the east.", "The north rises."],
        spoken(
            ("delhi", 10.0, 10.5),
            ("on", 11.6, 11.8),
            ("the", 11.8, 12.0),
            ("east", 12.02, 12.30),
            ("the", 12.52, 12.6),
            ("north", 12.6, 13.0),
            ("rises", 13.0, 13.5),
        ),
    )
    timings = derive_scene_timings(["Delhi on the east.", "The north rises."], words)
    cut = timings[0].end
    assert cut - 12.30 >= MIN_CUT_TAIL_SECONDS - 1e-9
    assert cut < 12.52
    assert timings[1].start == cut


def test_a_long_pause_still_cuts_at_the_next_lead_in():
    words = align_words(
        ["One two.", "Three four."],
        spoken(("one", 0.0, 0.4), ("two", 0.4, 0.8), ("three", 2.0, 2.4), ("four", 2.4, 2.8)),
    )
    timings = derive_scene_timings(["One two.", "Three four."], words)
    assert timings[0].end == pytest.approx(2.0 - LEAD_IN_SECONDS)


def test_sentence_cut_check_fails_a_cut_on_a_word_tail():
    from video_editor_pipelines.explainer_timing import SceneTiming, sentence_cuts_check

    tight = [
        SceneTiming(
            id="a",
            start=0.0,
            end=12.40,
            words=[{"word": "east.", "start": 12.02, "end": 12.52, "spoken_end": 12.30}],
        ),
        SceneTiming(
            id="b",
            start=12.40,
            end=14.0,
            words=[{"word": "The", "start": 12.52, "end": 12.6, "spoken_end": 12.6}],
        ),
    ]
    roomy = [
        SceneTiming(id="a", start=0.0, end=12.45, words=tight[0].words),
        SceneTiming(id="b", start=12.45, end=14.0, words=tight[1].words),
    ]
    check = sentence_cuts_check(tight)
    assert check.name == "sentence_cuts" and not check.ok and "a" in check.detail
    assert sentence_cuts_check(roomy).ok


def test_sentence_cut_check_reports_but_passes_sentences_spoken_without_a_pause():
    # Whisper often ends a word exactly where the next begins when the narrator
    # runs sentences together; there is no silence to cut into, so the latest
    # cut (just before the next word) is the best available, not a failure.
    from video_editor_pipelines.explainer_timing import SceneTiming, sentence_cuts_check

    touching = [
        SceneTiming(
            id="scene_9",
            start=49.05,
            end=54.60,
            words=[{"word": "rain.", "start": 54.32, "end": 54.64, "spoken_end": 54.64}],
        ),
        SceneTiming(
            id="scene_10",
            start=54.60,
            end=60.0,
            words=[{"word": "The", "start": 54.64, "end": 55.2, "spoken_end": 55.2}],
        ),
    ]
    check = sentence_cuts_check(touching)
    assert check.ok
    assert "pause too short" in check.detail and "scene_9" in check.detail


def test_a_very_short_pause_never_cuts_before_the_last_word_ends():
    words = align_words(
        ["Look on the east.", "The north."],
        spoken(
            ("look", 10.0, 10.5),
            ("on", 11.6, 11.8),
            ("the", 11.8, 12.0),
            ("east", 12.02, 12.30),
            ("the", 12.32, 12.6),
            ("north", 12.6, 13.0),
        ),
    )
    timings = derive_scene_timings(["Look on the east.", "The north."], words)
    assert 12.30 <= timings[0].end <= 12.32


def test_sentence_cut_check_passes_the_best_cut_a_short_pause_allows():
    # A 0.10 s pause cannot hold a 0.15 s tail plus a lead-in: the latest cut
    # before the next word is the best available, so the gate reports it.
    words = align_words(
        ["Look on the east.", "The north."],
        spoken(
            ("look", 10.0, 10.5),
            ("on", 11.6, 11.8),
            ("the", 11.8, 12.0),
            ("east", 12.02, 12.30),
            ("the", 12.40, 12.6),
            ("north", 12.6, 13.0),
        ),
    )
    timings = derive_scene_timings(["Look on the east.", "The north."], words)
    check = sentence_cuts_check(timings)
    assert check.ok and "scene_1" in check.detail


def test_align_words_times_a_substituted_token_over_its_whole_spoken_span():
    # "33" is written with 2 characters but spoken as 12; the word after it
    # must start where its own spoken characters start, not inside the span.
    pronunciations = {"33": "ముప్పైమూడుగాఉన్న"[:12]}
    spoken_33 = pronunciations["33"]
    assert len(spoken_33) == 12

    def say(text: str) -> str:
        return " ".join(pronunciations.get(token, token) for token in text.split())

    # one recognised token per 3 characters, 0.1 s each, after "cost" (0-0.4)
    recognised = spoken(("cost", 0.0, 0.4))
    for index in range(4):
        recognised.append(
            {
                "word": spoken_33[index * 3 : index * 3 + 3],
                "start": round(0.4 + index * 0.1, 3),
                "end": round(0.5 + index * 0.1, 3),
            }
        )
    recognised += spoken(("mulugu", 0.8, 1.2))

    words = align_words(["cost 33 mulugu"], recognised, spoken=say)

    assert [w["word"] for w in words] == ["cost", "33", "mulugu"]
    assert words[0]["start"] == 0.0
    assert words[1]["start"] == 0.4
    assert words[1]["spoken_end"] == 0.8  # spans the whole substitution
    assert words[2]["start"] == 0.8
    # start_char stays in written offsets
    assert [w["start_char"] for w in words] == [0, 4, 6]


SILENCE_STDERR = """\
[silencedetect @ 0x1] silence_start: 5.61
[silencedetect @ 0x1] silence_end: 6.21 | silence_duration: 0.6
[silencedetect @ 0x1] silence_start: 6.56
[silencedetect @ 0x1] silence_end: 6.91 | silence_duration: 0.35
[silencedetect @ 0x1] silence_start: 9.9
"""


def test_parse_silencedetect_pairs_starts_and_ends():
    assert parse_silencedetect(SILENCE_STDERR) == [(5.61, 6.21), (6.56, 6.91)]
    assert parse_silencedetect("") == []


def test_per_scene_timings_start_the_next_sentence_after_the_pause():
    text = "aaaa bbbb. cccc dddd"
    words, _ = per_scene_timings([text], [4.0], pauses=[[(1.5, 2.5)]])
    by = {w["word"]: w for w in words}
    assert by["cccc"]["start"] == pytest.approx(2.5, abs=0.01)
    assert by["bbbb."]["end"] == pytest.approx(1.5, abs=0.01)
    assert words[-1]["end"] == pytest.approx(4.0, abs=0.01)


def test_per_scene_timings_match_phrases_to_the_nearest_unused_pause():
    text = "aa bb. cc, dd ee"
    pauses = [(0.8, 1.2), (1.9, 2.2), (3.2, 3.4)]
    words, _ = per_scene_timings([text], [5.0], pauses=[pauses])
    by = {w["word"]: w for w in words}
    # the early pause (0.8-1.2) is left over; each boundary takes its nearest
    assert by["cc,"]["start"] == pytest.approx(2.2, abs=0.01)
    assert by["dd"]["start"] == pytest.approx(3.4, abs=0.01)


def test_per_scene_timings_without_usable_pauses_are_unchanged():
    text = "aaaa bbbb. cccc dddd"
    plain, plain_timings = per_scene_timings([text, text], [4.0, 3.0])
    for pauses in (None, [], [[], []], [[(0.5, 0.9)], []]):
        words, timings = per_scene_timings([text, text], [4.0, 3.0], pauses=pauses)
        if pauses == [[(0.5, 0.9)], []]:
            continue
        assert words == plain and timings == plain_timings
    # no phrase boundary to match: plain spread even with a pause present
    one, _ = per_scene_timings(["aaaa bbbb cccc"], [3.0])
    flat, _ = per_scene_timings(["aaaa bbbb cccc"], [3.0], pauses=[[(1.0, 1.4)]])
    assert one == flat


# tea-stall-anna-v1 scene 9 (Telugu): 11 phrase ends but only 9 interior pauses, since
# "అద్దె," and "మిల్లుకి," are spoken without one. Greedy nearest-pause matching gave a comma the
# sentence-end pause and pushed every later phrase about one phrase late (the last words
# collapsed onto the clip end). Pauses are silencedetect output on the real clip.
_S9_TEXT = (
    "ఇప్పుడు మొత్తం ₹15 ఒక్కసారి చూద్దాం. పాల రైతుకి ₹3.15 వెళ్తాయి, గ్యాస్‌కి ₹1.55. "
    "హెల్పర్‌కి ₹1.50, డెయిరీకి ₹1.05 పోతాయి. అద్దె, కప్పుకి కలిపి ₹1.35 పోతది. "
    "చెరకు రైతుకి 28 పైసలు, మిల్లుకి, టీ కంపెనీకి కలిపి 43 పైసలు వెళ్తాయి. "
    "ఆకు కోసిన అక్కకి 12 పైసలు వస్తాయి. చివరికి అన్నకి ₹5.57 మిగుల్తది."
)
_S9_SPOKEN = {
    "₹15": "పదిహేను రూపాయలు",
    "₹3.15": "మూడు రూపాయల పదిహేను పైసలు",
    "₹1.55": "ఒక రూపాయి యాభై ఐదు పైసలు",
    "₹1.50": "ఒకటిన్నర రూపాయి",
    "₹1.05": "ఒక రూపాయి ఐదు పైసలు",
    "₹1.35": "ఒక రూపాయి ముప్పై ఐదు పైసలు",
    "₹5.57": "ఐదు రూపాయల యాభై ఏడు పైసలు",
    "28": "ఇరవై ఎనిమిది",
    "43": "నలభై మూడు",
    "12": "పన్నెండు",
}
_S9_PAUSES = [
    (2.984, 3.643), (6.364, 6.962), (9.42, 9.954), (11.643, 12.151), (14.513, 15.116),
    (18.47, 19.018), (20.98, 21.466), (24.898, 25.388), (27.755, 28.253), (31.824, 32.08),
]  # fmt: skip
_S9_LENGTH = 32.08
#: clip-relative seconds from an STT of the real clip (absolute time - clip start 146.56)
_S9_TRUTH = {
    "అద్దె,": 15.2, "కప్పుకి": 15.58, "పోతది.": 18.16, "చెరకు": 19.08, "మిల్లుకి,": 21.58,
    "ఆకు": 25.52, "అక్కకి": 26.18, "చివరికి": 28.32, "అన్నకి": 28.98, "మిగుల్తది.": 31.4,
}  # fmt: skip


def test_per_scene_timings_comma_without_a_pause_does_not_shift_later_phrases():
    def read(text: str) -> str:
        # like ExplainerScript.spoken: swap the listed tokens, keep surrounding punctuation
        return re.sub(
            r"[\w₹.]+",
            lambda m: _S9_SPOKEN.get(m.group(0).rstrip("."), m.group(0).rstrip("."))
            + ("." if m.group(0).endswith(".") else ""),
            text,
        )

    words, _ = per_scene_timings(
        [_S9_TEXT], [_S9_LENGTH], pauses=[_S9_PAUSES], spoken=read
    )
    starts = {word["word"]: word["start"] for word in words}
    for word, truth in _S9_TRUTH.items():
        assert abs(starts[word] - truth) < 0.35, (word, starts[word], truth)


def test_per_scene_timings_never_pin_a_phrase_end_to_a_far_pause():
    # the only pause is 3 s from where "aaaa." should end: leave the words spread evenly
    text = "aaaa. bbbb cccc dddd eeee ffff gggg hhhh"
    pinned, _ = per_scene_timings([text], [8.0], pauses=[[(5.9, 6.3)]])
    plain, _ = per_scene_timings([text], [8.0])
    assert [w["start"] for w in pinned] == [w["start"] for w in plain]
