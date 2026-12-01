"""Cue-tied text beats: parsing, timing, placement, markup and QA."""

from __future__ import annotations

import re
from typing import Any

import pytest
from video_editor_core.adapters.from_scene_plan import from_scene_plan
from video_editor_core.safe_area import content_bottom, safe_box
from video_editor_core.text_beats import (
    END_SCREEN_SECONDS,
    TOP_BAND_LIMIT,
    Beat,
    Zones,
    beat_rect,
    beat_windows,
    calc_rect,
    counter_values,
    intersects,
    parse_beats,
    plan_scene_beats,
    progress_rect,
    render_beats,
    tally_rect,
)
from video_editor_pipelines.composition_qa import cue_problems, repeated_cue_advisories
from video_editor_pipelines.explainer_script import ScriptError, parse_explainer_script

SIZES = [(1920, 1080), (1080, 1920)]


def _spoken(*tokens: str, step: float = 1.0, offset: float = 0.0) -> list[dict[str, Any]]:
    return [
        {"word": token, "start": offset + step * i, "end": offset + step * i + 0.4}
        for i, token in enumerate(tokens)
    ]


WORDS = _spoken("coupon", "then", "fee", "is", "tax", "and", "loss", "at", "the", "end")


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------


def test_parse_defaults_place_by_scene():
    assert (
        parse_beats([{"text": "x", "cue": "y"}], visual="typographic", layout="big_stat")[0].place
        == "below_headline"
    )
    assert (
        parse_beats([{"text": "x", "cue": "y"}], visual="footage", has_calc=True)[0].place
        == "under_calc"
    )
    assert parse_beats([{"text": "x", "cue": "y"}], visual="footage")[0].place == "bottom_left"
    assert (
        parse_beats([{"text": "x", "cue": "y"}], visual="typographic", layout="waterfall")[0].style
        == "pill"
    )


@pytest.mark.parametrize(
    ("raw", "kwargs", "match"),
    [
        ("nope", {}, "list"),
        ([], {}, "at least one"),
        ([{"text": "x", "cue": "y"}] * 7, {}, "at most 6"),
        ([{"text": "x"}], {}, "cue"),
        ([{"cue": "y"}], {}, "text"),
        ([{"text": "x", "cue": "y", "colour": "red"}], {}, "unknown"),
        ([{"text": "x", "cue": "y", "style": "neon"}], {}, "style"),
        ([{"text": "x", "cue": "y", "place": "middle"}], {}, "place"),
        (
            [{"text": "x", "cue": "y", "place": "below_headline"}],
            {"layout": "waterfall"},
            "big_stat",
        ),
        ([{"text": "x", "cue": "y", "place": "under_calc"}], {}, "calc"),
        ([{"text": "x", "cue": "y", "place": "top_band"}], {"layout": "big_stat"}, "align: top"),
        ([{"text": "fees", "cue": "y", "style": "counter"}], {}, "counter"),
        ([{"text": "x", "cue": "y"}], {"layout": "ledger"}, "ledger"),
    ],
)
def test_malformed_beats_are_rejected(raw, kwargs, match):
    with pytest.raises(ValueError, match=match):
        parse_beats(raw, visual="typographic", **{"layout": "waterfall", **kwargs})


def test_counter_values():
    assert counter_values("₹2 → ₹17.58") == (2.0, 17.58, "₹", "", 2)
    assert counter_values("10 -> 1,200 km") == (10.0, 1200.0, "", "km", 0)
    assert counter_values("fees") is None


def _script(beats_yaml: str, extra: str = "") -> str:
    return (
        "---\ntitle: T\n---\n## S\nvisual: typographic\nlayout: big_stat\nheadline: ₹24\n"
        f"{extra}beats:\n{beats_yaml}narration: hi\n"
    )


def test_explainer_script_accepts_beats():
    script = parse_explainer_script(
        _script(
            '  - {text: "₹40 కూపన్", cue: "కూపన్"}\n  - {text: "₹2 → ₹17.58", cue: x, style: counter}\n'
        )
    )
    assert len(script.scenes[0].props["beats"]) == 2


@pytest.mark.parametrize(
    "beats_yaml",
    [
        "  - {text: x}\n",
        "  - {text: x, cue: y, style: neon}\n",
        "  - {text: x, cue: y, place: under_calc}\n",
        "  - {text: x, cue: y, place: top_band}\n",
        "  - just a string\n",
    ],
)
def test_explainer_script_rejects_malformed_beats(beats_yaml):
    with pytest.raises(ScriptError, match="beat"):
        parse_explainer_script(_script(beats_yaml))


def test_explainer_script_rejects_beats_on_a_map_scene():
    text = "---\ntitle: T\n---\n## S\nvisual: map\ncountry: India\nbeats:\n  - {text: x, cue: y}\nnarration: hi\n"
    with pytest.raises(ScriptError, match="beats"):
        parse_explainer_script(text)


# ---------------------------------------------------------------------------
# Timing
# ---------------------------------------------------------------------------


def test_a_beat_shows_from_its_cue_to_the_scene_end():
    windows = beat_windows([Beat("₹40", "coupon")], WORDS, 12.0)
    assert [(w.start, w.end) for w in windows] == [(0.0, 12.0)]


def test_until_ends_a_beat_on_a_later_phrase():
    windows = beat_windows([Beat("₹40", "fee", until="loss")], WORDS, 12.0)
    assert [(w.start, w.end) for w in windows] == [(2.0, 6.0)]


def test_the_next_beat_in_the_same_place_replaces_it_but_not_other_places():
    beats = [
        Beat("a", "coupon", place="bottom_left"),
        Beat("b", "fee", place="bottom_right"),
        Beat("c", "tax", place="bottom_left"),
    ]
    windows = {w.beat.text: (w.start, w.end) for w in beat_windows(beats, WORDS, 12.0)}
    assert windows == {"a": (0.0, 4.0), "b": (2.0, 12.0), "c": (4.0, 12.0)}


def test_tags_in_one_place_stay_together_until_a_non_tag_beat():
    beats = [
        Beat("t1", "coupon", style="tag"),
        Beat("t2", "fee", style="tag"),
        Beat("pill", "loss"),
    ]
    windows = {w.beat.text: (w.start, w.end) for w in beat_windows(beats, WORDS, 12.0)}
    assert windows == {"t1": (0.0, 6.0), "t2": (2.0, 6.0), "pill": (6.0, 12.0)}


def test_beats_resolve_in_listed_order():
    words = _spoken("loss", "x", "fee", "x", "loss")
    windows = beat_windows([Beat("a", "fee"), Beat("b", "loss")], words, 9.0)
    assert [(w.beat.text, w.start) for w in windows] == [("a", 2.0), ("b", 4.0)]


def test_an_unspoken_beat_is_dropped_and_a_too_short_one_too():
    windows = beat_windows([Beat("a", "nowhere"), Beat("b", "end")], WORDS, 9.3)
    assert windows == []


# ---------------------------------------------------------------------------
# Placement
# ---------------------------------------------------------------------------


def _all_zones(width: int, height: int) -> Zones:
    return Zones(
        tally=tally_rect(width, height),
        progress=progress_rect(width, height, 5),
        calc=calc_rect(width, height),
    )


def _inside_safe(rect, width: int, height: int) -> bool:
    sx, sy, sw, sh = safe_box(width, height)
    x, y, w, h = rect
    return (
        x >= sx
        and y >= sy
        and x + w <= sx + sw
        and y + h <= min(sy + sh, content_bottom(width, height))
    )


@pytest.mark.parametrize(("width", "height"), SIZES)
@pytest.mark.parametrize("place", ["bottom_left", "bottom_right", "under_calc", "top_band"])
@pytest.mark.parametrize("end_window", [False, True])
def test_every_place_is_inside_the_safe_box_and_clear_of_the_cards(
    width, height, place, end_window
):
    zones = _all_zones(width, height)
    rect = beat_rect(place, width, height, zones, end_window=end_window)
    assert rect is not None, place
    assert _inside_safe(rect, width, height)
    for box in zones.boxes():
        assert not intersects(rect, box), (place, rect, box)
    if end_window:
        assert rect[0] < width / 2
        assert rect[0] + rect[2] <= width / 2 + 1
    if place == "top_band":
        assert rect[1] + rect[3] <= round(height * TOP_BAND_LIMIT)


@pytest.mark.parametrize(("width", "height"), SIZES)
def test_bottom_right_moves_left_in_the_end_screen_window(width, height):
    zones = Zones()
    normal = beat_rect("bottom_right", width, height, zones)
    late = beat_rect("bottom_right", width, height, zones, end_window=True)
    assert normal is not None and late is not None
    assert late[0] < width / 2
    if width > height:
        assert normal[0] >= width / 2


def test_under_calc_needs_a_calc_card():
    assert beat_rect("under_calc", 1920, 1080, Zones()) is None


def test_top_band_sits_below_the_tally_and_progress_and_left_of_the_calc():
    zones = _all_zones(1920, 1080)
    rect = beat_rect("top_band", 1920, 1080, zones)
    assert rect is not None
    under = rect[1] >= zones.progress[1] + zones.progress[3]
    beside = rect[0] >= max(zones.tally[0] + zones.tally[2], zones.progress[0] + zones.progress[2])
    # A five-row strip fills the left of the top 40% on 16:9, so it goes beside.
    assert beside and not under
    assert rect[0] + rect[2] <= zones.calc[0]
    # With only a tally the band sits under it, full width up to the calc card.
    small = beat_rect("top_band", 1920, 1080, Zones(tally=zones.tally, calc=zones.calc))
    assert small is not None
    assert small[1] >= zones.tally[1] + zones.tally[3]
    assert small[1] + small[3] <= round(1080 * TOP_BAND_LIMIT)


def test_the_rects_match_the_adapter_cards():
    plan = {
        "job_id": "z",
        "aspect_ratio": "16:9",
        "scenes": [
            {
                "id": "s",
                "type": "footage",
                "duration_seconds": 6.0,
                "props": {
                    "tally": {"value": 351, "label": "బిల్లు"},
                    "calc": [{"label": "Food", "amount": 289}],
                    "progress": {"items": ["a", "b", "c"], "current": "b"},
                },
            }
        ],
    }
    layers = {layer.preset: layer.rect for layer in from_scene_plan(plan).scenes[0].layers}
    as_box = lambda r: (r.x, r.y, r.width, r.height)  # noqa: E731
    assert as_box(layers["tally"]) == tally_rect(1920, 1080)
    assert as_box(layers["calc"]) == calc_rect(1920, 1080)
    assert as_box(layers["progress"]) == progress_rect(1920, 1080, 3)


# ---------------------------------------------------------------------------
# Markup
# ---------------------------------------------------------------------------


def _windows(*beats: Beat):
    return beat_windows(list(beats), WORDS, 12.0)


def test_a_counter_steps_with_visibility_and_has_no_nested_opacity_animation():
    markup, css = render_beats(
        _windows(Beat("₹2 → ₹17.58", "fee", style="counter")), uid="t", width=1920, height=1080
    )
    assert "₹2" in markup and "₹17.58" in markup
    steps = re.findall(r'<span class="beat-step"[^>]*>', markup)
    assert len(steps) > 3
    # Only the .beat element animates opacity; its step spans use visibility.
    for name in re.findall(r"animation: (beat_[a-z]+_t_\d+)", " ".join(steps)):
        block = re.search(rf"@keyframes {name} \{{(.*?)\}} \}}", css, re.S)
        assert block is not None
        assert "opacity" not in block.group(1)
    assert "visibility" in css
    assert markup.count("animation: beat_t_") == 1  # the one .beat element


def test_group_wrappers_are_static():
    markup, css = render_beats(
        _windows(Beat("a", "coupon", style="tag"), Beat("b", "fee", style="tag")),
        uid="g",
        width=1920,
        height=1080,
    )
    assert markup.count('class="beat-group"') == 1  # two tags share one row
    assert not re.search(r"\.beat-group \{[^}]*animation", css)
    assert len(re.findall(r'class="beat beat-tag"', markup)) == 2


def test_a_stamp_tilts_and_pops_without_overshoot():
    _markup, css = render_beats(
        _windows(Beat("నష్టం", "loss", style="stamp")), uid="s", width=1920, height=1080
    )
    assert "rotate(-6deg) scale(1.12)" in css
    assert "scale(1.2" not in css and "scale(0.9" not in css


def test_delays_are_relative_to_the_layer_start():
    markup, _css = render_beats(
        _windows(Beat("x", "tax")), uid="d", width=1920, height=1080, t0=3.0
    )
    assert "linear 1.000s both" in markup


# ---------------------------------------------------------------------------
# The scene plan: adapter layers, big_stat slot, stage confinement
# ---------------------------------------------------------------------------


def _scene(props: dict[str, Any], *, kind: str = "typographic", seconds: float = 12.0):
    return {
        "id": "scene_1",
        "type": kind,
        "duration_seconds": seconds,
        "props": {"word_times": WORDS, **props},
    }


def _plan(*scenes, aspect: str = "16:9") -> dict[str, Any]:
    return {"job_id": "beats", "aspect_ratio": aspect, "scenes": list(scenes)}


def test_big_stat_below_headline_renders_inside_the_stage():
    plan = _plan(
        _scene({"layout": "big_stat", "headline": "₹24", "beats": [{"text": "కూపన్", "cue": "fee"}]})
    )
    scene = from_scene_plan(plan).scenes[0]
    typo = next(layer for layer in scene.layers if layer.preset == "typographic")
    assert "typo-beat-slot" in typo.content.text
    assert typo.content.text.index("typo-headline") < typo.content.text.index("typo-beat-slot")
    assert not [layer for layer in scene.layers if layer.preset == "beats"]


@pytest.mark.parametrize("aspect", ["16:9", "9:16"])
def test_overlay_beats_confine_the_stage_above_them(aspect):
    plan = _plan(
        _scene(
            {
                "layout": "big_stat",
                "headline": "₹24",
                "beats": [
                    {"text": "నష్టం", "cue": "loss", "style": "stamp", "place": "bottom_left"}
                ],
            }
        ),
        aspect=aspect,
    )
    composition = from_scene_plan(plan)
    height = composition.canvas.height
    scene = composition.scenes[0]
    beats = next(layer for layer in scene.layers if layer.preset == "beats")
    typo = next(layer for layer in scene.layers if layer.preset == "typographic")
    match = re.search(r"\.typo-0 \.typo-stage \{ bottom: (\d+)px; \}", typo.style["extra_css"])
    assert match is not None
    stage_bottom_edge = height - int(match.group(1))
    # The headline lives inside the stage, which ends above the beat.
    assert stage_bottom_edge <= beats.rect.y
    assert beats.time.start == pytest.approx(6.0, abs=0.05)


def test_beats_overlay_keeps_the_chart_full_size():
    """Opt-in: a small bottom tag must not shrink a waterfall (Swiggy v7 scene 8)."""
    beat = {"text": "₹24 < ₹50", "cue": "loss", "style": "tag", "place": "bottom_left"}
    confined = from_scene_plan(_plan(_scene({"layout": "big_stat", "headline": "₹24", "beats": [beat]})))
    overlay = from_scene_plan(
        _plan(_scene({"layout": "big_stat", "headline": "₹24", "beats": [beat], "beats_overlay": True}))
    )

    def stage_rules(composition):
        typo = next(layer for layer in composition.scenes[0].layers if layer.preset == "typographic")
        return re.findall(r"\.typo-0 \.typo-stage \{ (?:top|bottom): \d+px;", typo.style["extra_css"])

    assert stage_rules(confined)
    assert not stage_rules(overlay)
    # The beat itself still renders in the same place.
    def beat_rect(composition):
        return next(layer.rect for layer in composition.scenes[0].layers if layer.preset == "beats")

    assert beat_rect(overlay) == beat_rect(confined)


@pytest.mark.parametrize("aspect", ["16:9", "9:16"])
def test_footage_beats_avoid_tally_calc_and_progress(aspect):
    plan = _plan(
        _scene(
            {
                "tally": {"value": 351, "label": "బిల్లు"},
                "calc": [{"label": "Food", "amount": 289}],
                "progress": {"items": ["a", "b", "c", "d"], "current": "b"},
                "beats": [
                    {"text": "₹63 లోపే", "cue": "coupon", "style": "tag"},
                    {"text": "≈ ₹12 మాత్రమే", "cue": "tax", "place": "bottom_left"},
                    {"text": "అంచనా", "cue": "loss", "place": "top_band", "style": "stamp"},
                ],
            },
            kind="footage",
        ),
        aspect=aspect,
    )
    composition = from_scene_plan(plan)
    width, height = composition.canvas.width, composition.canvas.height
    layers = composition.scenes[0].layers
    cards = [
        (layer.rect.x, layer.rect.y, layer.rect.width, layer.rect.height)
        for layer in layers
        if layer.preset in {"tally", "calc", "progress"}
    ]
    beats = [layer for layer in layers if layer.preset == "beats"]
    assert len(beats) == 3
    for layer in beats:
        rect = (layer.rect.x, layer.rect.y, layer.rect.width, layer.rect.height)
        assert _inside_safe(rect, width, height)
        assert not any(intersects(rect, card) for card in cards)


def test_beats_in_the_last_20_seconds_keep_left_of_centre():
    plan = _plan(
        _scene(
            {"layout": "waterfall_missing_is_fine", "beats": []},
            kind="footage",
            seconds=30.0,
        )
    )
    plan["scenes"][0]["props"] = {
        "word_times": WORDS,
        "beats": [{"text": "తర్వాత", "cue": "loss", "place": "bottom_right"}],
    }
    composition = from_scene_plan(plan)
    layer = next(layer for layer in composition.scenes[0].layers if layer.preset == "beats")
    assert composition.duration - END_SCREEN_SECONDS < layer.time.end
    assert layer.rect.x < composition.canvas.width / 2


def test_a_beat_with_no_room_is_dropped_not_fatal():
    scene = _scene({"beats": [{"text": "x", "cue": "fee", "place": "under_calc"}]}, kind="footage")
    plan = plan_scene_beats(scene, index=0, seconds=12.0, width=1920, height=1080, words=WORDS)
    assert plan.overlays == []
    assert plan.dropped


def test_a_scene_without_beats_is_unchanged():
    props = {"layout": "big_stat", "headline": "₹24", "sub": "x"}
    a = from_scene_plan(_plan(_scene(dict(props))))
    b = from_scene_plan(_plan(_scene({**props, "beats": None})))
    assert a == b
    typo = next(layer for layer in a.scenes[0].layers if layer.preset == "typographic")
    assert "beat" not in typo.content.text
    assert "beat" not in typo.style["extra_css"]


# ---------------------------------------------------------------------------
# QA
# ---------------------------------------------------------------------------


def test_an_unspoken_beat_cue_fails_cue_problems():
    scene = _scene(
        {
            "layout": "big_stat",
            "headline": "₹24",
            "beats": [{"text": "a", "cue": "fee"}, {"text": "b", "cue": "biryani"}],
        }
    )
    assert cue_problems({"scenes": [scene]}) == ["scene_1: beat 'biryani'"]


def test_an_out_of_order_beat_cue_and_an_unspoken_until_fail():
    scene = _scene(
        {
            "layout": "big_stat",
            "headline": "₹24",
            "beats": [
                {"text": "a", "cue": "fee", "until": "never"},
                {"text": "b", "cue": "coupon"},
            ],
        }
    )
    assert cue_problems({"scenes": [scene]}) == [
        "scene_1: beat until 'never'",
        "scene_1: beat 'coupon' (out of order)",
    ]


def test_a_repeated_beat_cue_is_an_advisory():
    scene = _scene(
        {
            "layout": "big_stat",
            "headline": "₹24",
            "word_times": _spoken("fee", "and", "fee"),
            "beats": [{"text": "a", "cue": "fee"}],
        }
    )
    assert "scene_1: 'fee' x2" in repeated_cue_advisories({"scenes": [scene]})


def test_places_that_meet_in_the_end_screen_window_stack_instead_of_overlapping():
    scene = _scene(
        {
            "beats": [
                {"text": "₹63 లోపే", "cue": "coupon", "style": "tag", "place": "bottom_left"},
                {"text": "నష్టం", "cue": "fee", "style": "stamp", "place": "bottom_right"},
            ]
        },
        kind="footage",
    )
    plan = plan_scene_beats(
        scene, index=0, seconds=12.0, width=1920, height=1080, words=WORDS, end_window_from=0.0
    )
    assert len(plan.overlays) == 2
    a, b = (overlay.rect for overlay in plan.overlays)
    assert not intersects(a, b)
    assert all(rect[0] < 960 for rect in (a, b))
