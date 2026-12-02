from __future__ import annotations

import pytest
from video_editor_pipelines.explainer_script import (
    ExplainerScript,
    ScriptError,
    load_explainer_script,
    parse_explainer_script,
)

SCRIPT = """\
---
title: Why Google Paid $32 Billion For Wiz
aspect_ratio: 9:16
voice: sarang_en_narration
design: cream_editorial
reuse_threshold: 0.35
target_seconds: 50
---

## Scene 1 — The number
visual: typographic
layout: big_stat
headline: $32B
sub: Google's largest acquisition ever
narration: |
  Thirty-two billion dollars. That's what Google just paid.

## Scene 2 — The racks
visual: still
image: |
  two black server racks in a warm cream data centre
narration: |
  Wiz is five years old.
"""


def test_parses_front_matter_and_scenes():
    script = parse_explainer_script(SCRIPT)
    assert isinstance(script, ExplainerScript)
    assert script.title == "Why Google Paid $32 Billion For Wiz"
    assert script.aspect_ratio == "9:16"
    assert script.voice == "sarang_en_narration"
    assert script.reuse_threshold == 0.35
    assert script.target_seconds == 50.0
    assert [scene.id for scene in script.scenes] == ["scene_1", "scene_2"]
    first, second = script.scenes
    assert first.visual == "typographic"
    assert first.layout == "big_stat"
    assert first.props == {
        "headline": "$32B",
        "sub": "Google's largest acquisition ever",
    }
    assert second.visual == "still"
    assert second.image.startswith("two black server racks")
    assert second.subject == ""
    assert script.narration.startswith("Thirty-two billion dollars.")


def test_defaults_apply_when_front_matter_is_thin():
    script = parse_explainer_script(
        "---\ntitle: T\n---\n\n## One\nvisual: typographic\nlayout: definition\n"
        "term: Cloud\nnarration: A place for data.\n"
    )
    assert script.aspect_ratio == "9:16"
    assert script.caption_preset == "karaoke"
    assert script.design == "cream_editorial"
    assert script.reuse_threshold == 0.30
    assert script.target_seconds is None
    assert script.scenes[0].props == {"term": "Cloud"}


def test_subject_is_recorded_and_not_leaked_into_props():
    script = parse_explainer_script(
        SCRIPT.replace("visual: still", "visual: still\nsubject: racks")
    )
    assert script.scenes[1].subject == "racks"
    assert "subject" not in script.scenes[1].props


@pytest.mark.parametrize(
    ("block", "message"),
    [
        ("visual: photo\nimage: x\nnarration: y\n", "visual"),
        ("visual: typographic\nheadline: x\nnarration: y\n", "layout"),
        ("visual: typographic\nlayout: pie_chart\nnarration: y\n", "pie_chart"),
        ("visual: still\nnarration: y\n", "image"),
        ("visual: still\nimage: x\nnarration: '   '\n", "narration"),
    ],
)
def test_invalid_scene_is_rejected_with_the_scene_named(block: str, message: str):
    text = f"---\ntitle: T\n---\n\n## Bad scene\n{block}"
    with pytest.raises(ScriptError) as excinfo:
        parse_explainer_script(text)
    assert "Bad scene" in str(excinfo.value)
    assert message in str(excinfo.value)


def test_missing_front_matter_is_rejected():
    with pytest.raises(ScriptError, match="front matter"):
        parse_explainer_script("## One\nvisual: still\nimage: x\nnarration: y\n")


def test_missing_title_is_rejected():
    with pytest.raises(ScriptError, match="title"):
        parse_explainer_script(
            "---\naspect_ratio: 9:16\n---\n\n## One\nvisual: still\nimage: x\nnarration: y\n"
        )


def test_no_scene_headings_is_rejected():
    with pytest.raises(ScriptError, match="scene heading"):
        parse_explainer_script("---\ntitle: T\n---\n\nnothing here\n")


def test_invalid_yaml_in_a_scene_names_the_scene():
    with pytest.raises(ScriptError) as excinfo:
        parse_explainer_script(
            "---\ntitle: T\n---\n\n## Broken\nvisual: still\nimage: [unclosed\nnarration: y\n"
        )
    assert "Broken" in str(excinfo.value)


def test_threshold_out_of_range_is_rejected():
    with pytest.raises(ScriptError, match="reuse_threshold"):
        parse_explainer_script(SCRIPT.replace("reuse_threshold: 0.35", "reuse_threshold: 1.5"))


def test_load_reads_the_file(tmp_path):
    path = tmp_path / "script.md"
    path.write_text(SCRIPT, encoding="utf-8")
    assert load_explainer_script(path).title.startswith("Why Google")


PRONOUNCED = """\
---
title: Coasts
pronunciations:
  Kutch: Kuchh
  Sundarbans: Shoon-dor-bon
---

## Scene 1 — West
visual: still
image: a salt flat
narration: |
  The Rann of Kutch floods. Kutchi salt.

## Scene 2 — East
visual: still
image: a mangrove delta
narration: |
  The Sundarbans, the Sundarbans' tigers.
"""


def test_pronunciations_change_only_the_spoken_narration():
    # #346: the voice reads the spoken form; captions keep the display text.
    from video_editor_pipelines.explainer_script import parse_explainer_script

    script = parse_explainer_script(PRONOUNCED)
    assert script.pronunciations == {"Kutch": "Kuchh", "Sundarbans": "Shoon-dor-bon"}
    assert "Kutch floods" in script.narration
    spoken = script.spoken_narration
    assert "Rann of Kuchh floods." in spoken
    assert "Kutchi salt" in spoken  # whole words only
    assert "The Shoon-dor-bon, the Shoon-dor-bon' tigers." in spoken


def test_a_script_without_pronunciations_speaks_its_narration():
    from video_editor_pipelines.explainer_script import parse_explainer_script

    script = parse_explainer_script(SCRIPT)
    assert script.spoken_narration == script.narration


def test_malformed_pronunciations_fail_at_parse_time():
    from video_editor_pipelines.explainer_script import ScriptError, parse_explainer_script

    with pytest.raises(ScriptError, match="pronunciations"):
        parse_explainer_script(
            PRONOUNCED.replace("  Kutch: Kuchh\n  Sundarbans: Shoon-dor-bon\n", "  - Kutch\n")
        )


def test_voice_pace_parses_as_a_number():
    script = parse_explainer_script(SCRIPT.replace("---\n", "---\nvoice_pace: 1.15\n", 1))
    assert script.voice_pace == 1.15


def test_voice_pace_defaults_to_none():
    assert parse_explainer_script(SCRIPT).voice_pace is None


@pytest.mark.parametrize("bad", ["fast", "0.2", "2.5"])
def test_a_voice_pace_outside_0_5_to_2_is_refused(bad):
    with pytest.raises(ScriptError, match="voice_pace"):
        parse_explainer_script(SCRIPT.replace("---\n", f"---\nvoice_pace: {bad}\n", 1))


WATERFALL = """\
---
title: Tiffin teardown
---

## Scene 1 — Where the money goes
visual: typographic
layout: waterfall
unit: ₹
start: {label: Sales, value: 152000}
steps:
  - {label: Rent, value: -40000}
  - {label: Staff, value: -52000}
  - {label: Tips, value: 5000}
end: {label: Profit%s}
narration: |
  Sales, rent, staff and tips.
"""


def test_waterfall_scene_is_a_valid_layout_and_keeps_its_props():
    script = parse_explainer_script(WATERFALL % "")
    scene = script.scenes[0]
    assert scene.layout == "waterfall"
    assert scene.props["start"] == {"label": "Sales", "value": 152000}
    assert len(scene.props["steps"]) == 3


def test_waterfall_accepts_a_matching_explicit_end_value():
    parse_explainer_script(WATERFALL % ", value: 65000")


def test_waterfall_rejects_an_end_value_that_is_not_start_plus_steps():
    with pytest.raises(ScriptError, match="does not equal start \\+ steps = 65,000"):
        parse_explainer_script(WATERFALL % ", value: 66000")


def test_line_scene_is_a_valid_layout_and_keeps_mark_and_dots():
    script = parse_explainer_script(
        """\
---
title: Break-even
---

## Scene 1 — Break-even
visual: typographic
layout: line
slope: 60
intercept: -9120
x_range: [0, 250]
mark: {x: 152, label: Break-even}
dots:
  - {x: 90, label: Today}
  - {x: 220, label: Goal}
narration: |
  Today we are short, and the goal is far.
"""
    )
    scene = script.scenes[0]
    assert scene.layout == "line"
    assert scene.props["mark"] == {"x": 152, "label": "Break-even"}
    assert len(scene.props["dots"]) == 2


DONUT = """\
---
title: Costs
---

## Scene 1 — Split
visual: typographic
layout: donut
unit: ₹
parts:
  - {label: Rent, value: 40000}
  - {label: Staff, value: 60000}
center: {value: %s, label: monthly}
narration: |
  Rent and staff.
"""


def test_donut_accepts_a_centre_equal_to_the_sum_of_parts():
    scene = parse_explainer_script(DONUT % "100000").scenes[0]
    assert scene.layout == "donut"
    assert scene.props["center"]["value"] == 100000


def test_donut_rejects_a_centre_that_is_not_the_sum_of_parts():
    with pytest.raises(ScriptError, match="does not equal the sum of parts = 1,00,000"):
        parse_explainer_script(DONUT % "99000")


BIG_STAT = """\
---
title: End
---

## Scene 1 — Number
visual: typographic
layout: big_stat
headline: $32B
align: %s
narration: |
  Thirty-two billion.
"""


def test_big_stat_script_accepts_align_top():
    scene = parse_explainer_script(BIG_STAT % "top").scenes[0]
    assert scene.props["align"] == "top"


def test_big_stat_script_rejects_a_bad_align():
    with pytest.raises(ScriptError, match="align"):
        parse_explainer_script(BIG_STAT % "bottom")


ISO_SCENES = """\
---
title: Isometric
---

## Scene 1 — Waffle
visual: typographic
layout: waffle
%s
narration: |
  Thirty one of every hundred stays.

## Scene 2 — Bars
visual: typographic
layout: bar_compare
%s
bars:
  - {label: Gas, value: 40}
  - {label: Plate, value: 300}
narration: |
  Gas against plate.

## Scene 3 — Waterfall
visual: typographic
layout: waterfall
%s
unit: ₹
start: {label: Sales, value: 100}
steps:
  - {label: Rent, value: -%s}
  - {label: Staff, value: 5}
narration: |
  Sales, rent and staff.
"""


def iso_script(
    waffle: str = "value: 31",
    bars: str = "style: extruded",
    wf: str = "style: isometric",
    rent: str = "40",
) -> str:
    return ISO_SCENES % (waffle, bars, wf, rent)


def test_isometric_scenes_parse_and_keep_their_props():
    script = parse_explainer_script(iso_script())
    assert [scene.layout for scene in script.scenes] == ["waffle", "bar_compare", "waterfall"]
    assert script.scenes[0].props["value"] == 31
    assert script.scenes[1].props["style"] == "extruded"


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"waffle": "value: 120"}, "between 0 and 100"),
        ({"waffle": "value: 31\nstyle: cube"}, "isometric, flat.*'cube'"),
        ({"waffle": "headline: x"}, "needs a numeric `value`"),
        ({"bars": "style: stacked"}, "needs `slab`"),
        ({"bars": "style: stacked\nslab: 0.1"}, "at most 60"),
        ({"bars": "style: cube"}, "flat, extruded, stacked.*'cube'"),
        ({"bars": "style: extruded\nreference: {label: x}"}, "reference"),
        ({"wf": "style: cube"}, "flat, isometric.*'cube'"),
        ({"rent": "120"}, "below zero.*style: flat"),
    ],
)
def test_isometric_props_are_checked_at_parse_time(kwargs, message):
    with pytest.raises(ScriptError, match=message):
        parse_explainer_script(iso_script(**kwargs))


def test_a_flat_waterfall_may_dip_below_zero():
    parse_explainer_script(iso_script(wf="style: flat", rent="120"))


def test_music_gain_db_defaults_to_zero_and_parses_a_number():
    assert parse_explainer_script(SCRIPT).music_gain_db == 0.0
    louder = parse_explainer_script(SCRIPT.replace("target_seconds: 50", "music_gain_db: 8.5"))
    assert louder.music_gain_db == 8.5
    quieter = parse_explainer_script(SCRIPT.replace("target_seconds: 50", "music_gain_db: -3"))
    assert quieter.music_gain_db == -3.0


@pytest.mark.parametrize("bad", ['"loud"', "true", "60", "-90"])
def test_music_gain_db_rejects_non_numbers_and_absurd_values(bad):
    with pytest.raises(ScriptError, match="music_gain_db"):
        parse_explainer_script(SCRIPT.replace("target_seconds: 50", f"music_gain_db: {bad}"))


def test_music_mix_options_fade_the_bed_and_offset_the_stock_level():
    from music.mix import _build_filter_complex
    from video_editor_pipelines.explainer_pipeline import music_mix_options

    stock = music_mix_options(parse_explainer_script(SCRIPT))
    assert stock == {"music_gain_db": -14.0, "fade_in": 0.5, "fade_out": 1.5}
    boosted = music_mix_options(
        parse_explainer_script(SCRIPT.replace("target_seconds: 50", "music_gain_db: 10"))
    )
    assert boosted["music_gain_db"] == -4.0

    graph = _build_filter_complex(duration=60.0, **boosted)
    assert "volume=-4.0dB" in graph
    assert "afade=t=in:ss=0:d=0.5" in graph
    assert "afade=t=out:st=58.5:d=1.5" in graph
