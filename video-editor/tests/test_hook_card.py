"""The hook overlay: parsing, markup and the adapter layer."""

from __future__ import annotations

import re

import pytest
from video_editor_core.adapters.from_scene_plan import from_scene_plan
from video_editor_core.hook_card import Hook, HookBeat, parse_hook, render_hook
from video_editor_pipelines.explainer_script import ScriptError, parse_explainer_script


def test_parse_hook_defaults_and_validation():
    assert parse_hook(None) is None
    assert parse_hook({"headline": "  Why?  "}) == Hook(headline="Why?", sub="", seconds=3.0)
    assert parse_hook({"headline": "A", "sub": "b", "seconds": 5}).seconds == 5.0
    for bad in (
        {"headline": ""},
        {"sub": "no headline"},
        {"headline": "A", "seconds": 0.5},
        {"headline": "A", "seconds": 13},
        {"headline": "A", "seconds": "3"},
        {"headline": "A", "extra": 1},
        "just text",
    ):
        with pytest.raises(ValueError):
            parse_hook(bad)


def test_parse_hook_accepts_ten_and_twelve_seconds():
    assert parse_hook({"headline": "A", "seconds": 10}).seconds == 10.0
    assert parse_hook({"headline": "A", "seconds": 12}).seconds == 12.0


def test_parse_hook_rejects_thirteen_seconds():
    with pytest.raises(ValueError, match="between 1 and 12"):
        parse_hook({"headline": "A", "seconds": 13})


def test_parse_hook_single_form_stays_one_beat_at_zero():
    hook = parse_hook({"headline": "A", "sub": "b", "seconds": 10})
    assert hook == Hook(headline="A", sub="b", seconds=10.0)
    assert hook.beats == ()


def test_parse_hook_reads_timed_beats():
    hook = parse_hook(
        {
            "seconds": 10,
            "beats": [
                {"at": 0, "headline": "First", "sub": "one"},
                {"at": 4, "headline": "Second"},
            ],
        }
    )
    assert hook is not None
    assert hook.seconds == 10.0
    assert hook.headline == "" and hook.sub == ""
    assert hook.beats == (
        HookBeat(at=0.0, headline="First", sub="one"),
        HookBeat(at=4.0, headline="Second"),
    )


@pytest.mark.parametrize(
    "beats",
    [
        # non-ascending
        [{"at": 0, "headline": "A"}, {"at": 4, "headline": "B"}, {"at": 3, "headline": "C"}],
        # at >= seconds
        [{"at": 0, "headline": "A"}, {"at": 10, "headline": "B"}],
        # first beat not at 0
        [{"at": 1, "headline": "A"}],
        # too many beats
        [{"at": at, "headline": str(at)} for at in range(5)],
    ],
)
def test_parse_hook_rejects_bad_beats(beats):
    with pytest.raises(ValueError):
        parse_hook({"seconds": 10, "beats": beats})


def test_parse_hook_rejects_beats_and_a_top_level_headline():
    with pytest.raises(ValueError, match="cannot combine"):
        parse_hook(
            {
                "headline": "A",
                "seconds": 10,
                "beats": [{"at": 0, "headline": "B"}],
            }
        )


def test_markup_escapes_text_and_only_the_panel_animates():
    markup, css = render_hook(Hook("<b>₹34,000 & more</b>", "ఖర్చు <i>", 4.0), index=2, width=1080)
    assert "&lt;b&gt;₹34,000 &amp; more&lt;/b&gt;" in markup
    assert "ఖర్చు &lt;i&gt;" in markup
    assert "<b>" not in markup
    # one animation, on the panel itself, spanning `seconds`; children are static
    assert markup.count("animation:") == 1
    assert "hook_2 4.00s" in markup
    assert "@keyframes hook_2" in css
    assert "100% { opacity: 0;" in css  # gone by `seconds`
    assert "hook-headline" in css and "#FDB813" in css


def _font_size(css: str, selector: str) -> float:
    match = re.search(rf"{re.escape(selector)} \{{ font-size: ([\d.]+)px;", css)
    assert match is not None, f"no font-size for {selector} in {css!r}"
    return float(match.group(1))


def test_portrait_hook_scales_from_the_long_side():
    _, css = render_hook(Hook("Big hook", "sub"), index=0, width=1080, height=1920)
    assert _font_size(css, ".hook-0 .hook-headline") >= 70
    assert _font_size(css, ".hook-0 .hook-sub") == 40


def test_landscape_hook_output_is_unchanged():
    hook = Hook("Big hook", "sub", 4.0)
    markup_without_height, css_without_height = render_hook(hook, index=0, width=1920)
    markup_with_height, css_with_height = render_hook(
        hook, index=0, width=1920, height=1080
    )
    assert markup_with_height == markup_without_height
    assert css_with_height == css_without_height
    assert _font_size(css_with_height, ".hook-0 .hook-headline") == 72


def test_adapter_passes_the_portrait_frame_height_to_the_hook():
    composition = from_scene_plan(_plan({"headline": "Rent", "seconds": 2.5}))
    hook = next(layer for layer in composition.scenes[0].layers if layer.preset == "hook")
    assert _font_size(hook.style["extra_css"], ".hook-0 .hook-headline") >= 70


def _plan(hook=None, duration=6.0):
    props = {"hook": hook} if hook is not None else {}
    return {
        "job_id": "hook_job",
        "aspect_ratio": "9:16",
        "scenes": [
            {
                "id": "s1",
                "type": "narration",
                "duration_seconds": duration,
                "props": {**props, "tally": {"label": "cash", "value": 0}},
            }
        ],
    }


def test_a_scene_with_a_hook_gets_exactly_one_hook_layer():
    composition = from_scene_plan(
        _plan({"headline": "Rent <1>", "sub": "per month", "seconds": 2.5})
    )
    layers = composition.scenes[0].layers
    hooks = [layer for layer in layers if layer.preset == "hook"]
    assert len(hooks) == 1
    hook = hooks[0]
    assert hook.kind == "html" and hook.id == "scene_0_hook"
    assert "Rent &lt;1&gt;" in hook.content.text and "per month" in hook.content.text
    assert "2.50s" in hook.content.text
    # centred horizontally, ~70% wide, vertical centre at 38%
    assert hook.rect.x * 2 + hook.rect.width == 1080
    assert hook.rect.width == pytest.approx(1080 * 0.7, abs=1)
    assert hook.rect.y + hook.rect.height / 2 == pytest.approx(1920 * 0.38, abs=1)
    # z: above footage, below the tally chip
    tally = next(layer for layer in layers if layer.preset == "tally")
    assert hook.z > 0 and hook.z < tally.z


def test_a_scene_without_a_hook_gets_none():
    layers = from_scene_plan(_plan()).scenes[0].layers
    assert not [layer for layer in layers if layer.preset == "hook"]


def test_two_beats_become_layers_with_their_own_visible_windows():
    composition = from_scene_plan(
        _plan(
            {
                "seconds": 10,
                "beats": [
                    {"at": 0, "headline": "First beat", "sub": "one"},
                    {"at": 4, "headline": "Second beat"},
                ],
            },
            duration=10.0,
        )
    )
    hooks = [layer for layer in composition.scenes[0].layers if layer.preset == "hook"]
    assert [layer.id for layer in hooks] == ["scene_0_hook_0", "scene_0_hook_1"]
    assert (hooks[0].time.start, hooks[0].time.end) == pytest.approx((0.0, 4.0))
    assert (hooks[1].time.start, hooks[1].time.end) == pytest.approx((4.0, 10.0))
    assert "First beat" in hooks[0].content.text and "one" in hooks[0].content.text
    assert "Second beat" in hooks[1].content.text
    assert "First beat" not in hooks[1].content.text
    # Each layer keeps the card's own in/out animation for its window length.
    assert "hook_0 4.00s" in hooks[0].content.text
    assert "hook_1 6.00s" in hooks[1].content.text


def _script(hook_yaml: str) -> str:
    return (
        "---\ntitle: T\n---\n\n## Scene 1\nvisual: still\nimage: a still\n"
        f"narration: hello\n{hook_yaml}\n"
    )


def test_explainer_script_carries_a_hook_into_props():
    script = parse_explainer_script(_script("hook: {headline: Big, sub: small, seconds: 2}"))
    assert script.scenes[0].props["hook"] == {"headline": "Big", "sub": "small", "seconds": 2}


@pytest.mark.parametrize(
    "hook",
    ["hook: {headline: ''}", "hook: {sub: x}", "hook: {headline: A, seconds: 13}"],
)
def test_explainer_script_rejects_a_bad_hook(hook):
    with pytest.raises(ScriptError, match="hook"):
        parse_explainer_script(_script(hook))
