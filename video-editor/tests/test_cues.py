"""Cue matching: free (first occurrence) vs opt-in ``cue_order: ordered``."""

from __future__ import annotations

import pytest
from video_editor_core.cues import (
    cue_count,
    cue_order_error,
    find_cue,
    repeated_cues,
    resolve_cues,
    resolve_cues_ordered,
)
from video_editor_core.designs import load_design
from video_editor_core.typographic_scenes import render_typographic, resolve_item_times
from video_editor_pipelines.composition_qa import cue_problems, repeated_cue_advisories

DESIGN = load_design("cream_editorial")


def _spoken(*tokens: str, step: float = 1.0) -> list[dict]:
    return [
        {"word": token, "start": step * i, "end": step * i + 0.4} for i, token in enumerate(tokens)
    ]


# "rider" at 1 and 5, "app" at 3 and 7: both phrases occur twice.
WORDS = _spoken("so", "rider", "and", "app", "then", "rider", "then", "app")


def test_free_matching_takes_each_phrase_first_occurrence():
    times = resolve_cues(WORDS, {"item_0": "app", "item_1": "rider"}, lead=0.0)
    assert times == {"item_0": 3.0, "item_1": 1.0}


def test_ordered_matching_resolves_in_listed_order_to_increasing_times():
    cues = {"item_0": "app", "item_1": "rider"}
    times = resolve_cues_ordered(WORDS, cues, lead=0.0)
    # "app" first at 3.0, then "rider" must come after it: its second occurrence.
    assert times == {"item_0": 3.0, "item_1": 5.0}
    assert times["item_0"] < times["item_1"]


def test_ordered_matching_never_reuses_the_same_spoken_word():
    times = resolve_cues_ordered(WORDS, {"a": "rider", "b": "rider", "c": "rider"}, lead=0.0)
    assert times == {"a": 1.0, "b": 5.0}


def test_an_unresolved_ordered_phrase_leaves_the_cursor_in_place():
    times = resolve_cues_ordered(WORDS, {"a": "rider", "b": "nope", "c": "app"}, lead=0.0)
    assert times == {"a": 1.0, "c": 3.0}


def test_ordered_lead_is_clamped_to_the_start():
    assert resolve_cues_ordered(WORDS, {"a": "so"}, lead=0.08) == {"a": 0.0}


def test_cue_count_and_repeated_cues():
    assert cue_count(WORDS, "rider") == 2
    assert cue_count(WORDS, "so") == 1
    assert repeated_cues(WORDS, ["rider", "so", "rider", "app"]) == ["'rider' x2", "'app' x2"]


def test_find_cue_window_is_unchanged():
    assert find_cue(WORDS, "rider", after=2.0) == 5.0
    assert find_cue(WORDS, "rider", before=1.0) is None


def test_cue_order_values():
    assert cue_order_error(None) is None
    assert cue_order_error("ordered") is None
    assert cue_order_error("free") is None
    assert "cue_order" in (cue_order_error("sorted") or "")


def _bar_scene(**extra) -> dict:
    return {
        "id": "scene_10",
        "type": "typographic",
        "props": {
            "layout": "bar_compare",
            "bars": [
                {"label": "App", "value": 30, "cue": "app"},
                {"label": "Rider", "value": 22, "cue": "rider"},
            ],
            "word_times": WORDS,
            **extra,
        },
    }


def _delays(markup: str) -> list[float]:
    import re

    return [
        float(d)
        for d in re.findall(r'class="typo-bar-row" style="animation-delay:([\d.]+)s', markup)
    ]


def test_render_default_is_free_and_ordered_is_opt_in():
    free = _bar_scene()
    ordered = _bar_scene(cue_order="ordered")
    cues = {"item_0": "app", "item_1": "rider"}
    assert resolve_item_times(free, cues, WORDS) == {"item_0": 3.0, "item_1": 1.0}
    assert resolve_item_times(ordered, cues, WORDS) == {"item_0": 3.0, "item_1": 5.0}
    free_markup = render_typographic(free, DESIGN, index=1, duration=9.0, words=WORDS).markup
    ordered_markup = render_typographic(ordered, DESIGN, index=1, duration=9.0, words=WORDS).markup
    assert free_markup != ordered_markup
    ordered_delays = _delays(ordered_markup)
    assert ordered_delays == sorted(ordered_delays)


def test_render_without_cue_order_is_unchanged_by_an_explicit_free():
    a = render_typographic(_bar_scene(), DESIGN, index=1, duration=9.0, words=WORDS)
    b = render_typographic(_bar_scene(cue_order="free"), DESIGN, index=1, duration=9.0, words=WORDS)
    assert a == b


def test_an_out_of_order_ordered_cue_fails_cue_problems():
    words = _spoken("rider", "then", "app")  # rider only before app
    scene = _bar_scene(cue_order="ordered")
    scene["props"]["word_times"] = words
    assert cue_problems({"scenes": [scene]}) == ["scene_10: 'rider' (out of order)"]
    # The same scene under free matching passes.
    scene["props"].pop("cue_order")
    assert cue_problems({"scenes": [scene]}) == []


def test_an_ordered_cue_never_spoken_fails_without_the_out_of_order_tag():
    scene = _bar_scene(cue_order="ordered")
    scene["props"]["word_times"] = _spoken("app", "only")
    assert cue_problems({"scenes": [scene]}) == ["scene_10: 'rider'"]


def test_a_repeated_cue_phrase_raises_an_advisory_not_a_failure():
    plan = {"scenes": [_bar_scene()]}
    assert cue_problems(plan) == []
    advisories = repeated_cue_advisories(plan)
    assert "scene_10: 'app' x2" in advisories
    assert "scene_10: 'rider' x2" in advisories


def test_a_scene_with_unique_cues_has_no_repeated_advisory():
    scene = _bar_scene()
    scene["props"]["word_times"] = _spoken("app", "and", "rider")
    assert repeated_cue_advisories({"scenes": [scene]}) == []


@pytest.mark.parametrize("value", ["ordered", "free"])
def test_explainer_script_accepts_cue_order(value):
    from video_editor_pipelines.explainer_script import parse_explainer_script

    text = f"---\ntitle: T\n---\n## S\nvisual: typographic\nlayout: big_stat\nheadline: X\ncue_order: {value}\nnarration: hi\n"
    script = parse_explainer_script(text)
    assert script.scenes[0].props["cue_order"] == value


def test_explainer_script_rejects_an_unknown_cue_order():
    from video_editor_pipelines.explainer_script import ScriptError, parse_explainer_script

    text = "---\ntitle: T\n---\n## S\nvisual: typographic\nlayout: big_stat\nheadline: X\ncue_order: sorted\nnarration: hi\n"
    with pytest.raises(ScriptError, match="cue_order"):
        parse_explainer_script(text)
