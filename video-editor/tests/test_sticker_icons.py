"""The sticker icon look (``icon_style: sticker``) and its five animations."""

from __future__ import annotations

import re

import pytest
from video_editor_core.adapters.from_scene_plan import from_scene_plan
from video_editor_core.calc_card import CalcRow, parse_calc, render_calc_card, render_ledger
from video_editor_core.designs import load_design
from video_editor_core.icons import (
    COIN_DELAY_SECONDS,
    COIN_LAND_SECONDS,
    ICON_STYLES,
    IconError,
    icon_names,
    icon_svg,
)
from video_editor_core.typographic_scenes import SceneRenderError, render_typographic
from video_editor_pipelines.explainer_script import ScriptError, parse_explainer_script

DESIGN = load_design("cream_editorial")
STICKERS = [
    "truck",
    "store",
    "cup-soda",
    "candy",
    "factory",
    "plucker",
    "calendar",
    "indian-rupee",
    "tea-glass",
    "milk",
    "farmer",
    "helper",
    "lpg-cylinder",
    "sugarcane",
    "leaf",
]
POP_DELAY = re.compile(r"animation: sk_pop_t1 [^;]*var\(--d, 0s\) both")


def render(props: dict, *, style: str = "sticker", words=None, width: int = 1920, **kw):
    return render_typographic(
        {"id": "s", "type": "typographic", "props": props},
        DESIGN,
        index=1,
        duration=24.0,
        width=width,
        words=words,
        icon_style=style,
        **kw,
    )


def waterfall(**extra) -> dict:
    return {
        "layout": "waterfall",
        "unit": "₹",
        "start": {"label": "కప్పు", "value": 15, "icon": "tea-glass"},
        "steps": [
            {"label": "రైతు", "value": -3, "icon": "farmer", "cue": "రైతుకి"},
            {"label": "గ్యాస్", "value": -2, "icon": "lpg-cylinder", "cue": "గ్యాస్‌కి"},
        ],
        "end": {"label": "అన్న", "value": 10, "icon": "tea-glass", "cue": "అన్నకి"},
        **extra,
    }


def spoken(*pairs: tuple[str, float]) -> list[dict]:
    return [{"word": word, "start": at, "end": at + 0.4} for word, at in pairs]


def item_delays(markup: str) -> list[float]:
    return [float(v) for v in re.findall(r'style="animation-delay:[\d.]+s;--d:([\d.]+)s', markup)]


# ---- the set --------------------------------------------------------------------------


def test_the_sticker_set_is_exactly_the_approved_names():
    assert icon_names("sticker") == sorted(STICKERS)
    assert ICON_STYLES == ("line", "sticker")


@pytest.mark.parametrize("name", STICKERS)
def test_every_sticker_icon_loads_as_a_colour_baked_64_box(name):
    svg = icon_svg(name, "sticker")
    assert svg.startswith("<svg") and 'viewBox="0 0 64 64"' in svg
    assert "currentColor" not in svg and "<!--" not in svg
    assert 'class="sk-key"' in svg and 'class="sk-art"' in svg and "#fff" in svg
    assert f"sk-{name}" in svg


@pytest.mark.parametrize("name", STICKERS)
def test_every_sticker_icon_also_works_in_line_mode(name):
    svg = icon_svg(name)  # default style is line
    assert "currentColor" in svg and "sk-key" not in svg


def test_person_names_are_line_aliases():
    assert icon_svg("farmer") == icon_svg("user")
    assert icon_svg("helper") == icon_svg("hand-helping")
    assert icon_svg("plucker") == icon_svg("sprout")
    assert {"farmer", "helper", "plucker"} <= set(icon_names("line"))


def test_unknown_name_in_the_set_lists_the_available_ones():
    with pytest.raises(IconError, match=r"unknown icon 'coffee' \(sticker style\).*tea-glass"):
        icon_svg("coffee", "sticker")  # a line icon with no sticker
    with pytest.raises(IconError, match="icon_style must be one of"):
        icon_svg("milk", "neon")


# ---- the default is line, and unchanged ----------------------------------------------


def test_default_style_is_line_and_the_output_is_the_old_markup():
    default = render_typographic(
        {"id": "s", "type": "typographic", "props": waterfall()},
        DESIGN,
        index=1,
        duration=24.0,
        width=1920,
    )
    explicit = render(waterfall(), style="line")
    assert default.markup == explicit.markup and default.css == explicit.css
    assert 'class="typo-row-icon"' in default.markup
    assert "sk-" not in default.markup and "sk_" not in default.css
    assert "is-sticker" not in default.markup and "currentColor" in default.markup


def test_script_default_is_line_and_the_plan_carries_the_choice():
    text = (
        "---\ntitle: t\n---\n\n## One\nvisual: typographic\nlayout: big_stat\nheadline: 12\n"
        "icon: farmer\nnarration: hello world.\n"
    )
    assert parse_explainer_script(text).icon_style == "line"
    sticker = parse_explainer_script(text.replace("title: t", "title: t\nicon_style: sticker"))
    assert sticker.icon_style == "sticker" and sticker.icon_motion is None


def test_line_motion_is_opt_in_and_draws_strokes_on():
    plain = render(waterfall(), style="line")
    moving = render(waterfall(), style="line", icon_motion=True)
    assert "sk_pop" not in plain.css
    assert "sk_pop_t1" in moving.css and "sk_ldraw_t1" in moving.css
    assert 'pathLength="1"' in moving.markup and "is-line-motion" in moving.markup


# ---- sticker mode renders in every place icons live ------------------------------------


def test_waterfall_renders_stickers_at_one_and_a_half_times_the_line_size():
    line = render(waterfall(), style="line")
    sticker = render(waterfall())
    assert sticker.markup.count("is-sticker sk-") == 5  # 4 bar icons + the end item's coin
    assert "currentColor" not in sticker.markup
    size = lambda r: float(re.search(r"width:calc\(var\(--cw\) \* ([\d.]+)\)", r.markup).group(1))  # noqa: E731
    assert size(sticker) == pytest.approx(size(line) * 1.5, rel=0.02)


def test_waterfall_isometric_keeps_stickers():
    result = render(waterfall(style="isometric"))
    assert "is-sticker" in result.markup and "sk-pop" in result.markup


def test_big_stat_sequence_and_bar_compare_render_stickers():
    big = render({"layout": "big_stat", "headline": "12", "icon": "leaf"})
    assert 'class="typo-icon is-sticker"' in big.markup and "sk-leaf" in big.markup
    assert "sk-has-sway" in big.markup
    bars = render(
        {
            "layout": "bar_compare",
            "bars": [
                {"label": "a", "value": 5, "icon": "milk"},
                {"label": "b", "value": 9, "icon": "truck"},
            ],
        }
    )
    assert bars.markup.count("typo-icon-bar is-sticker") == 2 and "sk-has-bob" in bars.markup
    seq = render(
        {
            "layout": "sequence",
            "steps": [{"label": "a", "icon": "store"}, {"label": "b", "icon": "candy"}, "c"],
        }
    )
    assert seq.markup.count("typo-row-icon is-sticker") == 2


def test_calc_card_and_ledger_render_stickers_that_keep_their_colours():
    rows = parse_calc(
        [{"label": "గ్యాస్", "expr": "2 × 3", "amount": 6, "icon": "lpg-cylinder"}],
        icon_style="sticker",
    )
    markup, css = render_calc_card(
        rows, index=1, width=1920, reveal_at=[(1.0, 2.0)], icon_style="sticker"
    )
    assert 'class="calc-icon is-sticker"' in markup and "sk-lpg-cylinder" in markup
    assert "currentColor" not in markup and ".calc-icon.is-sticker" in css
    assert "--d: 1.00s" in markup and "overflow: visible" in css
    ledger_rows = [CalcRow("పాలు", "", -10, icon="milk"), CalcRow("అమ్మకం", "", 25, icon="store")]
    lmarkup, lcss = render_ledger(
        ledger_rows,
        total_label="లాభం",
        total=15,
        index=1,
        width=1920,
        duration=8.0,
        icon_style="sticker",
    )
    assert lmarkup.count('class="ledger-icon is-sticker"') == 2
    assert ".ledger-icon.is-sticker" in lcss and "sk_pop_l1" in lcss
    # line look stays as before
    plain, plain_css = render_calc_card(rows, index=1, width=1920, reveal_at=[(1.0, 2.0)])
    assert 'class="calc-icon"' in plain and "sk_" not in plain_css and "--d" not in plain


def test_a_bad_name_errors_with_the_available_names():
    with pytest.raises(SceneRenderError, match="unknown icon 'gas-bottle'.*lpg-cylinder"):
        render({"layout": "big_stat", "headline": "1", "icon": "gas-bottle"})
    with pytest.raises(SceneRenderError, match=r"coffee' \(sticker style\)"):
        render({"layout": "big_stat", "headline": "1", "icon": "coffee"})  # line-only icon
    with pytest.raises(ValueError, match="unknown icon 'zzz'"):
        parse_calc(
            [{"label": "x", "expr": "1 + 1", "amount": 2, "icon": "zzz"}], icon_style="sticker"
        )


def _script(front: str, scene: str) -> str:
    return (
        f"---\ntitle: t\n{front}---\n\n## One\nvisual: typographic\n{scene}narration: words here.\n"
    )


@pytest.mark.parametrize(
    "scene",
    [
        "layout: big_stat\nheadline: 12\nicon: nope\n",
        "layout: bar_compare\nbars:\n  - {label: a, value: 1, icon: nope}\n  - {label: b, value: 2}\n",
        "layout: waterfall\nunit: ₹\nstart: {label: a, value: 5}\n"
        "steps:\n  - {label: b, value: -1, icon: nope}\n  - {label: c, value: -1}\n"
        "end: {label: e, value: 3}\n",
        "layout: big_stat\nheadline: 12\nicon: coffee\n",
    ],
)
def test_a_bad_icon_fails_when_the_script_loads(scene):
    with pytest.raises(ScriptError, match=r"unknown icon.*available icons"):
        parse_explainer_script(_script("icon_style: sticker\n", scene))


def test_line_only_icon_loads_in_line_mode_and_a_bad_style_fails_at_load():
    parse_explainer_script(_script("", "layout: big_stat\nheadline: 12\nicon: coffee\n"))
    with pytest.raises(ScriptError, match="icon_style"):
        parse_explainer_script(_script("icon_style: neon\n", "layout: big_stat\nheadline: 12\n"))
    with pytest.raises(ScriptError, match="icon_motion"):
        parse_explainer_script(
            _script(
                "icon_style: sticker\nicon_motion: sometimes\n", "layout: big_stat\nheadline: 1\n"
            )
        )


# ---- the five animations ----------------------------------------------------------------


def test_pop_drawn_in_and_loop_keyframes_follow_the_item_reveal():
    result = render(waterfall())
    css = result.css
    assert "@keyframes sk_pop_t1" in css and "scale(1.14) rotate(3deg)" in css
    assert "rotate(-14deg)" in css and "cubic-bezier(.34,1.56,.64,1)" in css
    assert POP_DELAY.search(css)  # starts at the item's own --d
    assert "@keyframes sk_draw_t1" in css and "stroke-dashoffset: 1" in css
    assert "sk_fade_t1 0.35s ease-out calc(var(--d, 0s) + 0.15s)" in css
    for loop in ("sway", "breathe", "bob", "steam", "flick"):
        assert f"@keyframes sk_{loop}_t1" in css
    assert "infinite" in css and "Date.now" not in css and "setTimeout" not in result.markup
    assert 'class="sk-key"' in result.markup and "sk-has-breathe" in result.markup
    assert "sk-has-steam" in result.markup and "sk-has-flame" in result.markup


def test_pulse_and_ring_start_on_the_cue_word_and_coin_follows_its_item():
    words = spoken(("రైతుకి", 4.0), ("గ్యాస్‌కి", 7.5), ("అన్నకి", 13.0))
    result = render(waterfall(), words=words)
    # the three cued items carry their resolved word times in --d
    assert {4.0, 7.5, 13.0} <= set(item_delays(result.markup))
    assert "@keyframes sk_pulse_t1" in result.css and "scale(1.16)" in result.css
    assert "@keyframes sk_ring_t1" in result.css and "#E0283F" in result.css
    assert "animation: sk_pulse_t1 0.5s ease-in-out calc(var(--d, 0s) + 0.40s) both" in result.css
    assert "sk_ring_t1 0.8s ease-out calc(var(--d, 0s) + 0.40s) both" in result.css
    # the start item has no cue, so no pulse; the two cued steps and the cued end pulse
    assert result.markup.count("sk-has-pulse") == 3
    assert result.markup.count('class="sk-ring"') == 3


def test_pulse_is_off_for_an_uncued_step():
    props = waterfall()
    props["steps"][0]["cue"] = False
    result = render(props)
    assert result.markup.count('class="sk-ring"') == 2


def test_coin_keyframes_and_landing_time_follow_the_end_item():
    words = spoken(("అన్నకి", 13.0))
    result = render(waterfall(), words=words)
    assert result.markup.count('class="sk-coin"') == 1  # only the end item
    landing = 13.0 + COIN_DELAY_SECONDS + COIN_LAND_SECONDS
    (marked,) = re.findall(r'data-coin-at="([\d.]+)"', result.markup)
    assert float(marked) == pytest.approx(landing, abs=1e-3)
    assert "data-coin=" not in result.markup.replace("data-coin-at", "")
    css = result.css
    assert "@keyframes sk_coin_t1" in css and "translateY(var(--cf, -190%))" in css
    assert "@keyframes sk_catch_t1" in css and "scale(1.1, 0.92)" in css
    assert "calc(var(--d, 0s) + 0.30s)" in css  # 0.3 s after the item appears
    # the coin pulse waits for the landing
    assert ".sk-has-coin .sk-pulse" in css
    assert render(waterfall()).markup.count("sk-has-coin") == 1
    off = waterfall()
    off["end"]["coin"] = False
    assert "sk-coin" not in render(off).markup


def test_calc_coin_row_starts_after_its_amount_lands():
    rows = parse_calc(
        [{"label": "చాయ్", "expr": "5 × 3", "amount": 15, "icon": "tea-glass", "coin": True}],
        icon_style="sticker",
    )
    markup, css = render_calc_card(
        rows, index=1, width=1920, reveal_at=[(1.0, 2.0)], icon_style="sticker"
    )
    assert "--cs:2.300s" in markup  # amount at 2.0 s + 0.3 s
    (landing,) = re.findall(r'data-coin-at="([\d.]+)"', markup)
    assert float(landing) == pytest.approx(2.0 + COIN_DELAY_SECONDS + COIN_LAND_SECONDS, abs=1e-3)
    assert "var(--cs, calc(var(--d, 0s) + 0.30s))" in css


# ---- the coin sound ---------------------------------------------------------------------


def _plan(props: dict, **extra) -> dict:
    return {
        "job_id": "coin_icons",
        "aspect_ratio": "16:9",
        "design": "cream_editorial",
        "scenes": [
            {
                "id": "s0",
                "type": "typographic",
                "duration_seconds": 5.0,
                "props": {"layout": "big_stat", "headline": "9"},
            },
            {"id": "s1", "type": "typographic", "duration_seconds": 24.0, "props": props},
        ],
        **extra,
    }


def _icon_coins(composition):
    return [cue for cue in composition.audio if "_icon_coin_" in cue.id]


def test_the_coin_sound_is_scheduled_at_the_landing_time():
    props = waterfall(word_times=spoken(("రైతుకి", 9.0), ("గ్యాస్‌కి", 12.0), ("అన్నకి", 18.0)))
    composition = from_scene_plan(_plan(props) | {"icon_style": "sticker"})
    (cue,) = _icon_coins(composition)
    # scene 1 starts at 5.0 s; word times are absolute, the clip-relative cue is 13.0 s
    assert cue.id == "scene_1_icon_coin_0"
    assert cue.start == pytest.approx(5.0 + 13.0 + COIN_DELAY_SECONDS + COIN_LAND_SECONDS, abs=1e-3)
    assert 0 < cue.duration <= 0.5 and cue.source.endswith(".wav")
    page = next(layer for layer in composition.scenes[1].layers if layer.preset == "typographic")
    (marked,) = re.findall(r'data-coin-at="([\d.]+)"', page.content.text)
    assert cue.start == pytest.approx(5.0 + float(marked), abs=1e-3)


def test_no_coin_sound_for_line_style_or_when_tally_sound_is_off():
    props = waterfall(word_times=spoken(("అన్నకి", 18.0)))
    assert _icon_coins(from_scene_plan(_plan(props))) == []
    sticker = {"icon_style": "sticker"}
    assert len(_icon_coins(from_scene_plan(_plan(props) | sticker))) == 1
    assert _icon_coins(from_scene_plan(_plan(props) | sticker | {"tally_sound": False})) == []


def test_a_calc_coin_row_schedules_its_own_sound():
    props = {
        "layout": "big_stat",
        "headline": "9",
        "calc": [{"label": "చాయ్", "expr": "5 × 3", "amount": 15, "icon": "tea-glass", "coin": True}],
        "word_times": [{"word": "15", "start": 8.0, "end": 8.4}],
    }
    composition = from_scene_plan(_plan(props) | {"icon_style": "sticker"})
    (cue,) = _icon_coins(composition)
    assert cue.start == pytest.approx(5.0 + 3.0 + COIN_DELAY_SECONDS + COIN_LAND_SECONDS, abs=1e-3)
