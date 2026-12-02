"""``icon:`` on calc rows, ledger rows, waterfall bars and sequence steps."""

from __future__ import annotations

import pytest
from video_editor_core.calc_card import CalcRow, parse_calc, render_calc_card, render_ledger
from video_editor_core.designs import load_design
from video_editor_core.icons import IconError, icon_names, icon_svg
from video_editor_core.typographic_scenes import (
    SceneRenderError,
    icon_errors,
    render_typographic,
)
from video_editor_pipelines.explainer_script import ScriptError, load_explainer_script

DESIGN = load_design("cream_editorial")
VENDORED = (
    "milk leaf coffee cup-soda indian-rupee factory truck calendar cloud-rain user "
    "hand-helping sprout briefcase candy"
).split()
CUSTOM = ["lpg-cylinder", "tea-glass", "sugarcane"]


def render(props: dict, width: int = 1080):
    return render_typographic(
        {"id": "s", "type": "typographic", "props": props},
        DESIGN,
        index=1,
        duration=8.0,
        width=width,
    )


def waterfall(**extra) -> dict:
    return {
        "layout": "waterfall",
        "unit": "₹",
        "start": {"label": "పాలు", "value": 15, "icon": "milk"},
        "steps": [
            {"label": "గ్యాస్", "value": 3, "icon": "lpg-cylinder"},
            {"label": "టీ", "value": 2, "icon": "tea-glass"},
        ],
        "end": {"label": "అన్న", "icon": "store"},
        **extra,
    }


@pytest.mark.parametrize("name", VENDORED + CUSTOM)
def test_every_new_icon_loads(name):
    svg = icon_svg(name)
    assert svg.startswith("<svg") and "currentColor" in svg and "<!--" not in svg
    assert name in icon_names()


@pytest.mark.parametrize("name", CUSTOM)
def test_custom_icons_use_lucide_line_style(name):
    svg = icon_svg(name)
    assert 'viewBox="0 0 24 24"' in svg
    assert 'fill="none"' in svg and 'stroke-width="2"' in svg
    assert "stroke-linecap=\"round\"" in svg and "<path" in svg


def test_waterfall_icons_render_in_every_bar_label():
    result = render(waterfall())
    assert result.markup.count('class="typo-row-icon"') == 4
    assert result.markup.count("typo-icon-svg") == 4
    assert "typo-wf-label" in result.markup


def test_waterfall_bad_icon_raises_with_available_names():
    props = waterfall()
    props["steps"][0]["icon"] = "gas-bottle"
    with pytest.raises(SceneRenderError, match="unknown icon 'gas-bottle'.*lpg-cylinder"):
        render(props)


def test_waterfall_bad_end_icon_raises():
    props = waterfall()
    props["end"]["icon"] = "nope"
    with pytest.raises(SceneRenderError, match="waterfall `end`"):
        render(props)


def test_waterfall_isometric_keeps_icons():
    result = render(waterfall(style="isometric"))
    assert 'class="typo-row-icon"' in result.markup


def test_waterfall_without_icons_is_unchanged():
    props = waterfall()
    for entry in (props["start"], *props["steps"], props["end"]):
        entry.pop("icon")
    assert "typo-row-icon" not in render(props).markup


def test_waterfall_shows_paise_and_decimals_option():
    props = {
        "layout": "waterfall",
        "unit": "₹",
        "start": {"label": "a", "value": 15},
        "steps": [{"label": "b", "value": 0.12}, {"label": "c", "value": -0.12}],
        "end": {"label": "e"},
    }
    assert "₹0.12" in render(props).markup
    whole = {**props, "start": {"label": "a", "value": 15}, "steps": [
        {"label": "b", "value": 2}, {"label": "c", "value": 3}], "decimals": 2}
    markup = render(whole).markup
    assert "₹15.00" in markup and "+₹2.00" in markup
    with pytest.raises(SceneRenderError, match="decimals"):
        render({**whole, "decimals": 5})


def test_sequence_step_icon_renders_left_of_label():
    result = render(
        {
            "layout": "sequence",
            "steps": [
                {"label": "milk", "icon": "milk"},
                {"label": "boil", "icon": "flame"},
                "serve",
            ],
        }
    )
    assert result.markup.count('class="typo-row-icon"') == 2
    first = result.markup.index("typo-row-icon")
    assert first < result.markup.index("milk</span>")


def test_sequence_bad_icon_raises():
    with pytest.raises(SceneRenderError, match="unknown icon"):
        render({"layout": "sequence", "steps": [{"label": "a", "icon": "zzz"}, "b", "c"]})


def test_calc_rows_icon_and_unknown_key_check():
    rows = parse_calc(
        [{"label": "గ్యాస్", "expr": "2 × 3", "amount": 6, "icon": "lpg-cylinder"}]
    )
    assert rows[0].icon == "lpg-cylinder"
    markup, css = render_calc_card(rows, index=1, width=1080, reveal_at=[0.3])
    assert 'class="calc-icon"' in markup and "typo-icon-svg" in markup
    assert ".calc-icon" in css
    # the amount cell is a separate span after the label, so the icon cannot overlap it
    assert markup.index("calc-icon") < markup.index("calc-amount")


def test_calc_bad_icon_is_a_value_error_at_parse_time():
    with pytest.raises(ValueError, match="unknown icon 'zzz'"):
        parse_calc([{"label": "x", "expr": "1 + 1", "amount": 2, "icon": "zzz"}])


def test_ledger_rows_render_icons_and_bad_icon_raises():
    rows = [CalcRow("పాలు", "", -10, icon="milk"), CalcRow("అమ్మకం", "", 25, icon="store")]
    markup, css = render_ledger(
        rows, total_label="లాభం", total=15, index=1, width=1080, duration=8.0
    )
    assert markup.count('class="ledger-icon"') == 2
    assert ".ledger-icon" in css
    with pytest.raises(IconError):
        render_ledger(
            [CalcRow("x", "", 1, icon="zzz")],
            total_label="t", total=1, index=1, width=1080, duration=8.0,
        )


def test_icon_errors_helper_flags_unknown_names():
    assert icon_errors(waterfall(), "waterfall") is None
    bad = waterfall()
    bad["steps"][1]["icon"] = "teaglass"
    assert "teaglass" in (icon_errors(bad, "waterfall") or "")
    assert icon_errors({"steps": [{"label": "a", "icon": "q"}]}, "sequence")


def test_script_loader_rejects_unknown_waterfall_icon(tmp_path):
    script = tmp_path / "s.md"
    script.write_text(
        "---\ntitle: t\n---\n\n"
        "## scene_1\n\n```yaml\nvisual: typographic\nlayout: waterfall\nunit: ₹\n"
        "start: {label: a, value: 1, icon: milk}\n"
        "steps:\n  - {label: b, value: 1, icon: nope}\n  - {label: c, value: 1}\n"
        "end: {label: e}\n```\n\nnarration text here.\n",
        encoding="utf-8",
    )
    with pytest.raises((ScriptError, ValueError)):
        load_explainer_script(script)


def test_decimal_tally_and_paise_calc_amounts():
    from video_editor_core.tally_chip import money, parse_tally, render_tally, tally_places

    assert parse_tally({"label": "x", "value": 10.8}).value == 10.8
    assert tally_places([15, 10.8, 9.25, 5.57]) == 2
    assert tally_places([15, 10, 9]) == 0
    assert money(10.8, places=2) == "₹10.80" and money(-4.2, places=2) == "−₹4.20"
    assert money(34000) == "₹34,000"
    markup, _ = render_tally(parse_tally({"label": "x", "value": 10.8}), 15, index=1, width=1080, places=2)
    assert "₹10.80" in markup and "₹15.00" in markup and "−₹4.20" in markup
    rows = parse_calc(
        [
            {"label": "a", "expr": "", "amount": -4.20},
            {"label": "b", "expr": "", "amount": 0.12, "in_tally": False},
        ]
    )
    card, _ = render_calc_card(rows, index=1, width=1080, reveal_at=[0.3, 0.6])
    assert "−₹4.20" in card and "₹0.12" in card and "+₹0.12" not in card
