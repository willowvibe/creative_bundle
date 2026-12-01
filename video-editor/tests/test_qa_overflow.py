"""The ``text_overflow`` gate: clipped or off-canvas copy once a scene has landed."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from video_editor_core.adapters.from_scene_plan import from_scene_plan
from video_editor_core.hyperframes_cli import hyperframes_available
from video_editor_pipelines import composition_qa
from video_editor_pipelines.composition_qa import (
    OVERFLOW_PROBE_LEAD,
    overflow_probe_times,
    text_overflow_problems,
)

LONG_HEADLINE = "₹1,23,45,678.90/ఆర్డర్కు_ఫీజు"  # no spaces: a nowrap run
CALC_WRAP = "ఒక చాలా పొడవైన లేబుల్ ఇది ఖచ్చితంగా రెండు లైన్లకు వెళ్తుంది (2023లో ₹2) అదనపు పదాలు"


def _scene(scene_id: str, props: dict[str, Any], seconds: float = 3.0) -> dict[str, Any]:
    return {
        "id": scene_id,
        "type": "typographic",
        "duration_seconds": seconds,
        "narration": "x",
        "props": props,
    }


def _plan(*scenes: dict[str, Any], aspect: str = "16:9") -> dict[str, Any]:
    return {"job_id": "overflow", "aspect_ratio": aspect, "scenes": list(scenes)}


def _issue(code: str, text: str, time: float, **overflow: float) -> dict[str, Any]:
    return {"code": code, "text": text, "time": time, "times": [time], "overflow": overflow}


# ---------------------------------------------------------------------------
# Probe times and the report reader (no browser)
# ---------------------------------------------------------------------------


def test_one_probe_per_scene_just_before_its_end():
    composition = from_scene_plan(
        _plan(
            _scene("a", {"layout": "big_stat", "headline": "₹24"}, 3.0),
            _scene("b", {"layout": "big_stat", "headline": "₹50"}, 4.0),
        )
    )
    probes = overflow_probe_times(composition)
    assert [scene_id for scene_id, _ in probes] == ["a", "b"]
    for (_scene_id, time), scene in zip(probes, composition.scenes, strict=True):
        assert time == pytest.approx(scene.end - OVERFLOW_PROBE_LEAD, abs=1e-3)
        # Never at the scene start, where calc rows are still max-height 0.
        assert time > scene.start + 0.5


def test_a_text_issue_fails_with_scene_id_and_text():
    probes = [("scene_1", 2.9), ("scene_2", 5.9)]
    report = {
        "issues": [
            _issue("canvas_overflow", LONG_HEADLINE, 2.9, right=310.0),
            _issue("text_box_overflow", CALC_WRAP, 5.9, bottom=40.0),
        ]
    }
    problems = text_overflow_problems(report, probes)
    assert len(problems) == 2
    assert problems[0].startswith("scene_1: ") and "canvas_overflow 310px" in problems[0]
    assert problems[1].startswith("scene_2: ") and "text_box_overflow 40px" in problems[1]


def test_box_only_issues_and_textless_issues_pass():
    report = {
        "issues": [
            {"code": "container_overflow", "text": "", "time": 2.9, "overflow": {"left": 55}},
            _issue("canvas_overflow", "", 2.9, bottom=5.0),
        ]
    }
    assert text_overflow_problems(report, [("scene_1", 2.9)]) == []


def test_the_same_text_is_reported_once_with_its_worst_overflow():
    report = {
        "issues": [
            _issue("text_box_overflow", "x", 2.9, bottom=4.0),
            _issue("canvas_overflow", "x", 2.9, right=90.0),
        ]
    }
    assert text_overflow_problems(report, [("s", 2.9)]) == ["s: 'x' (canvas_overflow 90px)"]


def test_a_report_without_issues_cannot_pass():
    with pytest.raises(ValueError):
        text_overflow_problems({}, [("s", 1.0)])


def test_the_gate_fails_closed_when_inspect_breaks(tmp_path: Path, monkeypatch):
    def broken(*_a, **_k):
        raise RuntimeError("chrome missing")

    monkeypatch.setattr(composition_qa, "inspect_project", broken)
    composition = from_scene_plan(_plan(_scene("a", {"layout": "big_stat", "headline": "₹24"})))
    check = composition_qa._text_overflow_check(tmp_path, composition, "hyperframes")
    assert check.name == "text_overflow"
    assert check.ok is False
    assert "chrome missing" in check.detail


def test_the_gate_is_in_gather_composition_qa(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(composition_qa, "load_glyph_manifest", lambda *a, **k: {})
    monkeypatch.setattr(composition_qa, "check_project", lambda *a, **k: "0 issues")
    monkeypatch.setattr(composition_qa, "snapshot_project", lambda *a, **k: [Path("f.png")])
    monkeypatch.setattr(composition_qa, "frame_stddev", lambda path: 40.0)
    seen: dict[str, Any] = {}

    def fake_inspect(project_dir, *, at, cli_path):
        seen["at"] = list(at)
        return {"issues": [_issue("canvas_overflow", LONG_HEADLINE, at[0], right=300.0)]}

    monkeypatch.setattr(composition_qa, "inspect_project", fake_inspect)
    checks = composition_qa.gather_composition_qa(
        composition_dir=tmp_path / "composition",
        plan=_plan(_scene("scene_1", {"layout": "big_stat", "headline": LONG_HEADLINE})),
        frame_dir=tmp_path / "frames",
    )
    check = next(c for c in checks if c.name == "text_overflow")
    assert check.ok is False
    assert "scene_1" in check.detail
    assert seen["at"] == [pytest.approx(3.0 - OVERFLOW_PROBE_LEAD, abs=1e-3)]


# ---------------------------------------------------------------------------
# Real fixtures through HyperFrames + headless Chrome
# ---------------------------------------------------------------------------

needs_hyperframes = pytest.mark.skipif(
    not hyperframes_available(), reason="hyperframes CLI is not installed"
)


def _gate(tmp_path: Path, plan: dict[str, Any]):
    from video_editor_core.compile_composition import compile_composition

    composition = from_scene_plan(plan)
    project = tmp_path / "composition"
    compile_composition(composition, project)
    return composition_qa._text_overflow_check(project, composition, "hyperframes")


@needs_hyperframes
@pytest.mark.slow
def test_real_probe_fails_a_long_nowrap_headline_and_a_wrapped_calc_row(tmp_path: Path):
    check = _gate(
        tmp_path,
        _plan(
            _scene("scene_1", {"layout": "big_stat", "headline": LONG_HEADLINE}),
            _scene("scene_2", {"layout": "big_stat", "headline": "₹24", "sub": "ok"}),
            _scene(
                "scene_3",
                {
                    "layout": "big_stat",
                    "headline": "₹2",
                    "calc": [{"label": CALC_WRAP, "amount": 2}],
                },
            ),
        ),
    )
    assert check.ok is False, check.detail
    assert "scene_1:" in check.detail
    assert "scene_3:" in check.detail
    assert "scene_2:" not in check.detail


@needs_hyperframes
@pytest.mark.slow
def test_real_probe_passes_a_short_headline(tmp_path: Path):
    check = _gate(
        tmp_path,
        _plan(_scene("scene_1", {"layout": "big_stat", "headline": "₹24", "sub": "ఫీజు"})),
    )
    assert check.ok is True, check.detail


@needs_hyperframes
@pytest.mark.slow
def test_a_calc_row_that_fits_once_landed_passes_though_hidden_at_the_start(tmp_path: Path):
    """At t=0 the row is still ``max-height: 0`` with overflow hidden; it is not probed."""
    plan = _plan(
        _scene(
            "scene_1",
            {"layout": "big_stat", "headline": "₹2", "calc": [{"label": "ఫీజు", "amount": 2}]},
        )
    )
    composition = from_scene_plan(plan)
    assert all(time > 1.0 for _id, time in overflow_probe_times(composition))
    check = _gate(tmp_path, plan)
    assert check.ok is True, check.detail
