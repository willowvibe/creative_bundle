"""`ve footage-edit`: edit-list loading, frame-exact timeline, piece planning, captions, commands."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError
from video_editor_pipelines.footage_edit import captions, render
from video_editor_pipelines.footage_edit import timeline as tl
from video_editor_pipelines.footage_edit.edl import Edit, load_edit

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/footage_edit/nuts-laddu.yaml"


def make_edit(shots: list[dict], **kw: object) -> Edit:
    return Edit.model_validate({"slug": "t", "footage": "/nonexistent", "shots": shots, **kw})


# ---------------------------------------------------------------- loading
def test_shot_frames_round_and_speed() -> None:
    e = make_edit([{"clip": 1, "in": 0.0, "out": 10.0, "speed": 2.5}, {"photo": "x", "dur": 3.8}])
    assert [s.frames(30) for s in e.shots] == [120, 114]


def test_shot_needs_one_source_and_valid_range() -> None:
    with pytest.raises(ValidationError, match="exactly one"):
        make_edit([{"clip": 1, "photo": "a", "in": 0, "out": 1}])
    with pytest.raises(ValidationError, match="must be after"):
        make_edit([{"clip": 1, "in": 5, "out": 4}])
    with pytest.raises(ValidationError, match="unknown transition"):
        make_edit([{"clip": 1, "in": 0, "out": 4, "trans": "spin"}])


def test_voice_anchor_list_and_long_form() -> None:
    e = make_edit(
        [
            {
                "clip": 1,
                "in": 0,
                "out": 4,
                "vo": [[3, 4.49, 10.36, 0.3], {"scene": 4, "start": 0, "end": 2}],
            }
        ]
    )
    a, b = e.shots[0].vo
    assert (a.scene, a.start, a.end, a.at) == (3, 4.49, 10.36, 0.3)
    assert (b.scene, b.at) == (4, 0.0)


def test_relative_paths_resolve_against_yaml(tmp_path: Path) -> None:
    f = tmp_path / "proj" / "edit.yaml"
    f.parent.mkdir()
    f.write_text(
        yaml.safe_dump({"slug": "t", "footage": "raw", "shots": [{"photo": "a", "dur": 2}]})
    )
    e = load_edit(f)
    base = f.parent.resolve()
    assert e.footage_dir == base / "raw"
    assert e.out == base / "out"
    assert e.voice_path(3) == base / "audio" / "s03.mp3"


# ---------------------------------------------------------------- timeline
def three_shots() -> Edit:
    # 60, 90 and 30 frames; dissolve (9) into shot 1, whip (10) into shot 2
    return make_edit(
        [
            {"clip": 1, "in": 0, "out": 2, "trans": "cut"},
            {"clip": 2, "in": 0, "out": 6, "speed": 2.0, "trans": "dis"},
            {"photo": "p", "dur": 1.0, "trans": "whip"},
        ]
    )


def test_starts_and_total_are_frame_exact() -> None:
    e = three_shots()
    assert tl.shot_frames(e) == [60, 90, 30]
    assert tl.start_frames(e) == [0, 51, 131]
    assert tl.total_frames(e) == 60 + 90 + 30 - 9 - 10 == 161
    assert tl.starts(e)[1] == pytest.approx(51 / 30)


def test_first_shot_transition_is_ignored() -> None:
    e = three_shots()
    assert tl.trans_frames(e, 0) == 0
    assert tl.trans_frames(e, 3) == 0


def test_pieces_cover_the_timeline_without_gaps() -> None:
    e = three_shots()
    pieces = tl.plan_pieces(e)
    assert [(p.kind, p.shot) for p in pieces] == [
        ("body", 0),
        ("trans", 1),
        ("body", 1),
        ("trans", 2),
        ("body", 2),
    ]
    assert sum(p.frames for p in pieces) == tl.total_frames(e)
    pos = 0
    for p in pieces:
        assert p.start == pos
        pos += p.frames
    body0, trans1, body1 = pieces[:3]
    assert (body0.a, body0.b) == (0, 51)  # shot 0 minus the 9-frame tail
    assert (trans1.a, trans1.frames, trans1.xfade) == (51, 9, "fade")
    assert (body1.a, body1.b) == (9, 80)  # head 9 in, tail 10 out


def test_shot_too_short_for_its_transitions() -> None:
    e = make_edit(
        [
            {"clip": 1, "in": 0, "out": 2},
            {"clip": 2, "in": 0, "out": 0.5, "trans": "fade"},  # 15 frames < 21 + 21
            {"clip": 3, "in": 0, "out": 2, "trans": "fade"},
        ]
    )
    with pytest.raises(ValueError, match="too short"):
        tl.plan_pieces(e)


def test_overlays_title_label_step_and_list() -> None:
    e = make_edit(
        [
            {"clip": 1, "in": 0, "out": 2, "title": 2, "step": 1, "vo": [[1, 0, 1.0, 0.5]]},
            {
                "clip": 2,
                "in": 0,
                "out": 3,
                "label": "Black sesame",
                "label_at": 1.0,
                "trans": "cut",
            },
        ],
        steps={1: "Soak"},
        list_overlay={"voice": 1, "until": 2.0, "items": ["A", "B"], "times": [0.1, 0.4]},
    )
    ov = {o.png: o for o in tl.overlays(e)}
    s1 = 59 / 30
    assert ov["title.png"].t0 == pytest.approx(0.3)
    assert ov["title.png"].t1 == pytest.approx(s1 + 3.0 - 0.4)  # runs over the next shot
    assert ov["step_1.png"].t1 == pytest.approx(4.4)
    assert ov["label_black_sesame.png"].t0 == pytest.approx(s1 + 1.0)
    assert ov["list_panel.png"].t0 == pytest.approx(0.2) and ov["list_panel.png"].pop is None
    assert ov["list_01.png"].t0 == pytest.approx(0.9) and ov["list_01.png"].pop == -22.0
    # shot-local windows: the title touches both shots
    assert [p for p, _, _ in tl.shot_overlays(e, 1)].count("title.png") == 1
    sfx = tl.sfx_events(e)
    assert any(n == "pop.wav" and t == pytest.approx(0.3) and g == -11.0 for n, t, g in sfx)


def test_voice_overlap_warning_and_swoosh() -> None:
    e = make_edit(
        [
            {"clip": 1, "in": 0, "out": 2, "vo": [[1, 0, 3.0, 0.0]]},
            {"clip": 2, "in": 0, "out": 2, "trans": "whip", "vo": [[2, 0, 1.0, 0.0]]},
        ]
    )
    ev, warns = tl.voice_events(e)
    assert [v.scene for v in ev] == [1, 2]
    assert len(warns) == 1 and "voice overlap" in warns[0]
    assert any(
        n == "swoosh.wav" and t == pytest.approx(50 / 30 - 0.15) and g == -12.0
        for n, t, g in tl.sfx_events(e)
    )


def test_laddu_example_reproduces_the_build_script_timeline() -> None:
    e = load_edit(EXAMPLE)
    assert len(e.shots) == 46
    assert tl.total_frames(e) == 6924
    assert len(tl.plan_pieces(e)) == 91
    assert tl.endcard_start(e) == pytest.approx(tl.starts(e)[-1])


# ---------------------------------------------------------------- captions
NARRATION = """# x

## Scene 1 — Hook
visual: typographic
narration: |
  First line here. Second one?
  Third sentence!

## Scene 2 — More
narration: |
  Only one.
"""


def test_narration_scenes_and_sentences() -> None:
    sc = captions.narration_scenes(NARRATION)
    assert sc == {1: "First line here. Second one? Third sentence!", 2: "Only one."}
    assert captions.split_sentences(sc[1]) == ["First line here.", "Second one?", "Third sentence!"]


def test_sentences_map_to_chunks_by_midpoint_and_share_time_by_length() -> None:
    sents = ["aaaa.", "bb.", "cccccccc."]  # 5, 3, 9 chars: midpoints 2.5/17, 6.5/17, 12.5/17
    chunks = [(10.0, 0.0, 4.0), (20.0, 5.0, 9.0)]  # equal 4 s chunks -> edge at 0.5
    cues = captions.map_sentences(sents, chunks)
    assert [c[2] for c in cues] == sents
    (a0, b0, _), (a1, b1, _), (a2, b2, _) = cues
    assert a0 == 10.0 and b0 == pytest.approx(10.0 + 4.0 * 5 / 8 - 0.05)
    assert a1 == pytest.approx(10.0 + 4.0 * 5 / 8)
    assert (a2, b2) == (20.0, pytest.approx(24.0 - 0.05))  # the long sentence owns chunk 2


def test_build_cues_and_srt() -> None:
    ev = [tl.VoiceEvent(1.0, 1, 0.0, 3.0), tl.VoiceEvent(8.0, 2, 0.0, 1.0)]
    cues = captions.build_cues(NARRATION, ev)
    assert len(cues) == 4 and cues[-1][2] == "Only one."
    srt = captions.to_srt(cues)
    assert srt.startswith("1\n00:00:01,000 --> ")
    assert captions.srt_time(3723.4567) == "01:02:03,457"


def test_build_cues_missing_scene() -> None:
    with pytest.raises(ValueError, match="Scene 9"):
        captions.build_cues(NARRATION, [tl.VoiceEvent(0.0, 9, 0.0, 1.0)])


# ---------------------------------------------------------------- ffmpeg commands
def test_placebo_crop_push_and_none() -> None:
    e = three_shots()
    assert render.placebo_crop(e.shots[0], 2.0, 30) == ""
    s = e.shots[0].model_copy(update={"zoom": "punch", "focus": (0.6, 0.45)})
    out = render.placebo_crop(s, 2.0, 30)
    assert "min(t/0.433,1)" in out and "iw*0.6-cw/2" in out and "ih*0.45-ch/2" in out


def test_piece_commands(tmp_path: Path) -> None:
    e = make_edit(
        [{"clip": 1, "in": 0, "out": 2}, {"endcard": True, "dur": 2, "trans": "fade"}],
        endcard={"photo": "p"},
        watermark={"png": "wm.png"},
        out_dir=str(tmp_path),
    )
    ctx = render.Ctx(e)
    segs = [tmp_path / "a.mp4", tmp_path / "b.mp4"]
    body0, trans1, body1 = tl.plan_pieces(e)
    cmd = " ".join(render.piece_cmd(ctx, body0, segs, tmp_path / "o.mp4"))
    assert "trim=start_frame=0:end_frame=39" in cmd and "overlay=0:0" in cmd
    assert "enable='1'" in cmd  # ends before the end card: no fade
    cmd = " ".join(render.piece_cmd(ctx, trans1, segs, tmp_path / "o.mp4"))
    assert "xfade=transition=fadeblack:duration=0.7000" in cmd
    assert "fade=out:st=0.050:d=0.3" in cmd and "lte(t,0.350)" in cmd
    cmd = " ".join(render.piece_cmd(ctx, body1, segs, tmp_path / "o.mp4"))
    assert "wm.png" not in cmd and "[v0]null[v]" in cmd  # on the end card: no watermark


def test_kitchen_sound_choice(monkeypatch: pytest.MonkeyPatch) -> None:
    e = make_edit(
        [
            {"clip": 1, "in": 2, "out": 8, "speed": 1.25},
            {"clip": 1, "in": 2, "out": 8, "speed": 3.0},
            {"clip": 1, "in": 2, "out": 8, "kitchen": {"clip": 2, "at": 4.0}},
        ]
    )
    monkeypatch.setattr(Edit, "clip_path", lambda self, n: Path(f"/raw/{n}.mp4"))
    monkeypatch.setattr(render, "_has_audio", lambda p: True)
    out = Path("/x.wav")
    slow = render.kitchen_cmd(e, e.shots[0], 4.8, out)
    fast = render.kitchen_cmd(e, e.shots[1], 2.0, out)
    over = render.kitchen_cmd(e, e.shots[2], 6.0, out)
    assert slow and "atempo=1.25,aresample=48000" in slow and "6.0" in slow
    assert fast and "atempo" not in " ".join(fast) and fast[fast.index("-t") + 1] == "2.0"
    assert over and "/raw/2.mp4" in over and over[over.index("-ss") + 1] == "4.0"
