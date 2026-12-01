"""Sequence ``focus`` dimming and ``highlight`` sweeps."""

from __future__ import annotations

import re

import pytest
from video_editor_core.designs import load_design
from video_editor_core.typographic_scenes import SceneRenderError, render_typographic

DESIGN = load_design("cream_editorial")
WORDS = [
    {"word": "find", "start": 1.0, "end": 1.3},
    {"word": "watch", "start": 3.0, "end": 3.3},
    {"word": "fix", "start": 5.0, "end": 5.3},
]


def render(props: dict, *, words=WORDS):
    return render_typographic(
        {"id": "scene_1", "type": "typographic", "props": props},
        DESIGN,
        index=1,
        duration=8.0,
        width=1080,
        words=words,
    )


def _steps(markup: str) -> list[str]:
    return re.findall(r'(<div class="typo-step[^"]*" style="[^"]*">)', markup)


def test_focus_dims_each_step_from_the_next_items_cue():
    result = render({"layout": "sequence", "steps": ["Find", "Watch", "Fix"], "focus": True})
    steps = _steps(result.markup)
    assert len(steps) == 3
    # Step k carries the next item's reveal as --n; the dim starts there.
    assert "--n:3.000s" in steps[0]
    assert "--n:5.000s" in steps[1]
    assert "--n:" not in steps[2]  # the last step never dims
    assert "animation: tp_dim_1 0.35s ease-out var(--n, 9999s) both" in result.css
    assert result.markup.count('class="typo-step-body"') == 3


def test_focus_dims_with_a_filter_never_a_nested_opacity_animation():
    css = render({"layout": "sequence", "steps": ["Find", "Watch", "Fix"], "focus": True}).css
    block = re.search(r"@keyframes tp_dim_1 \{(.*?)\} \}", css, re.S)
    assert block is not None
    assert "filter" in block.group(1)
    assert not re.search(r"(?<![\w-])opacity:", block.group(1))


def test_without_focus_nothing_is_dimmed():
    result = render({"layout": "sequence", "steps": ["Find", "Watch", "Fix"]})
    assert "tp_dim" not in result.css
    assert "typo-step-body" not in result.markup
    assert all("--n:" not in step for step in _steps(result.markup))


def test_highlight_substrings_get_the_sweep_markup():
    result = render(
        {
            "layout": "sequence",
            "steps": [
                {"label": "Find 60% of orders", "cue": "find", "highlight": ["60%"]},
                "Watch",
                {"label": "Fix 28% profit", "cue": "fix", "highlight": ["28%"]},
            ],
        }
    )
    assert '<span class="typo-hl">60%</span>' in result.markup
    assert '<span class="typo-hl">28%</span>' in result.markup
    assert "tp_hl_1" in result.css
    # The sweep times off the step's own reveal (--d).
    steps = _steps(result.markup)
    assert "--d:" in steps[0] and "--d:" in steps[2]
    assert "--d:" not in steps[1]


def test_a_highlight_not_in_the_label_is_rejected():
    with pytest.raises(SceneRenderError, match="highlight"):
        render(
            {
                "layout": "sequence",
                "steps": [{"label": "Find", "highlight": ["nope"]}, "Watch", "Fix"],
            }
        )


def test_focus_must_be_a_boolean():
    with pytest.raises(SceneRenderError, match="focus"):
        render({"layout": "sequence", "steps": ["Find", "Watch", "Fix"], "focus": "yes"})


def test_the_connector_starts_below_item_1():
    markup = render({"layout": "sequence", "steps": ["Find", "Watch", "Fix"]}).markup
    first_connector = markup.index('class="typo-connector"')
    assert first_connector > markup.index("1. Find")
    assert markup.count('class="typo-connector"') == 2
