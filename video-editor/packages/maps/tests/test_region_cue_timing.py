"""A cued region fills on its spoken cue, not after a long outline sweep."""

from __future__ import annotations

import re

from video_editor_core.designs import load_design
from video_editor_maps.scenes import render_map

DESIGN = load_design("paper_editorial")


def render(props: dict, *, duration: float = 6.0, words=None):
    return render_map(
        {"id": "scene_1", "type": "map", "props": props},
        DESIGN,
        index=1,
        duration=duration,
        width=1920,
        height=1080,
        words=words,
    )


def test_a_cued_region_fills_on_its_word_not_after_the_outline():
    words = [
        {"word": "western", "start": 2.0, "end": 2.2},
        {"word": "ghats", "start": 2.2, "end": 2.5},
    ]
    result = render(
        {
            "country": "India",
            "bbox": "72,7,84,22",
            "regions": [{"name": "Western Ghats", "cue": "western ghats"}],
        },
        duration=6.0,
        words=words,
    )
    ghost = re.search(r"\.map-1 \.map-ghost-wrap \{(.*?)\}", result.css, re.S)
    assert ghost is not None
    fill = re.search(r"map_region_fill_1_0 ([\d.]+)s \S+ ([\d.]+)s both", ghost.group(1))
    assert fill is not None
    fill_seconds, fill_delay = float(fill.group(1)), float(fill.group(2))
    assert fill_delay <= 2.1
    assert fill_delay + fill_seconds <= 2.5
    draw = re.search(r"map_region_draw_1_0_0 ([\d.]+)s \S+ ([\d.]+)s both", ghost.group(1))
    assert draw is not None
    draw_seconds, draw_delay = float(draw.group(1)), float(draw.group(2))
    assert draw_seconds <= 0.45
    assert draw_delay <= 2.1
