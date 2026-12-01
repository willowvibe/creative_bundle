"""Cue-tied text beats: short lines that land on a spoken phrase.

A typographic or footage scene may carry up to six ``beats``::

    beats:
      - {text: "₹40 కూపన్ · చివర్లో", cue: "కూపన్"}
      - {text: "₹2 → ₹17.58", cue: "పదిహేడు", style: counter}
      - {text: "నష్టం", cue: "నష్టం", style: stamp, place: bottom_right}

A beat shows from its ``cue`` (a spoken phrase; beats resolve in listed order,
each after the previous one) until its ``until`` phrase, the next beat in the
same place, or the scene's end. Consecutive ``tag`` beats in one place sit in
a row and stay together until the next non-tag beat there.

Placement never overlaps the tally chip (top left), the progress strip under
it, the calc card (top right) or a big_stat headline, and stays inside
:func:`safe_area.safe_box` and above :func:`safe_area.content_bottom`:

* ``below_headline`` (big_stat default) renders *inside* the big_stat stage,
  in a fixed-height slot under the headline/sub, so it is laid out with them.
* ``bottom_left`` / ``bottom_right`` sit above the caption band; on a
  typographic scene the stage is confined above them.
* ``under_calc`` (footage default when a calc card shows) sits under the card.
* ``top_band`` stays inside the top 40%, below the tally/progress and left of
  the calc card. On a big_stat it needs ``align: top`` and joins the in-flow
  slot inside that top block.

In the film's last 20 s (YouTube's end screen owns the right half) every
overlay rect keeps ``x < width / 2``.

HyperFrames drops a child's opacity animation inside an opacity-animated
parent, so only each beat element animates opacity/transform; group
wrappers are static, and a counter steps its digits with ``visibility``.
Motion is calm: fade plus an 8 px rise over 0.35 s; a stamp pops from 1.12x
with no overshoot. Telugu text is HTML drawn by Chrome, never ffmpeg drawtext.
"""

from __future__ import annotations

import html
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from video_editor_core.cues import find_cue, resolve_cues_ordered
from video_editor_core.fonts import font_stack
from video_editor_core.safe_area import content_bottom, safe_box

Box = tuple[int, int, int, int]

MAX_BEATS = 6
PLACES = ("below_headline", "bottom_left", "bottom_right", "under_calc", "top_band")
STYLES = ("pill", "tag", "stamp", "counter")
#: Places rendered inside the big_stat stage rather than as an overlay layer.
SLOT_PLACES = frozenset({"below_headline", "top_band"})

BEAT_IN_SECONDS = 0.35
BEAT_RISE_PX = 8
BEAT_OUT_SECONDS = 0.25
STAMP_POP_SECONDS = 0.25
STAMP_TILT_DEG = -6
#: A beat shorter than this on screen is dropped rather than flashed.
MIN_BEAT_SECONDS = 0.6
#: The counter climbs to its value over this long, in this many steps.
COUNTER_SECONDS = 1.0
COUNTER_STEPS = 12
#: YouTube's end screen owns the right half of the film's last seconds.
END_SCREEN_SECONDS = 20.0
#: ``top_band`` stays inside this share of the height.
TOP_BAND_LIMIT = 0.40

INK = "#1B1B1B"
CREAM = "#FFF4DE"
MUTED = "#5A4A3A"
INK_RED = "#C0262D"

_KEYS = frozenset({"text", "sub", "cue", "until", "place", "style"})
_COUNTER = re.compile(
    r"^\s*(?P<a_pre>[^\d\s→-]*)\s*(?P<a>\d[\d,]*(?:\.\d+)?)\s*(?P<a_suf>[^\d→]*?)\s*"
    r"(?:→|->)\s*(?P<b_pre>[^\d\s]*)\s*(?P<b>\d[\d,]*(?:\.\d+)?)\s*(?P<b_suf>.*?)\s*$"
)


@dataclass(frozen=True)
class Beat:
    text: str
    cue: str
    sub: str = ""
    until: str = ""
    place: str = "bottom_left"
    style: str = "pill"


@dataclass(frozen=True)
class BeatWindow:
    """A beat's resolved, scene-relative on-screen window."""

    position: int
    beat: Beat
    start: float
    end: float


def default_place(visual: str, layout: str, has_calc: bool) -> str:
    if visual == "typographic" and layout == "big_stat":
        return "below_headline"
    if visual == "footage" and has_calc:
        return "under_calc"
    return "bottom_left"


def _text(value: Any, where: str, *, required: bool) -> str:
    if value is None or value is False:
        if required:
            raise ValueError(f"{where} needs a non-empty string")
        return ""
    if not isinstance(value, str | int | float) or isinstance(value, bool):
        raise ValueError(f"{where} must be a string, got {value!r}")
    text = str(value).strip()
    if required and not text:
        raise ValueError(f"{where} needs a non-empty string")
    return text


def counter_values(text: str) -> tuple[float, float, str, str, int] | None:
    """``"₹2 → ₹17.58"`` -> ``(2, 17.58, "₹", "", 2)``; ``None`` when not a counter."""
    match = _COUNTER.match(text)
    if match is None:
        return None
    a, b = match.group("a"), match.group("b")
    places = max(len(n.split(".")[1]) if "." in n else 0 for n in (a, b))
    prefix = match.group("b_pre") or match.group("a_pre")
    suffix = match.group("b_suf") or match.group("a_suf")
    return float(a.replace(",", "")), float(b.replace(",", "")), prefix, suffix.strip(), places


def parse_beats(
    raw: object,
    *,
    visual: str,
    layout: str = "",
    has_calc: bool = False,
    align: str = "",
) -> tuple[Beat, ...]:
    """Validate a scene's ``beats`` list; ``()`` when absent, ``ValueError`` when malformed."""
    if raw is None:
        return ()
    if isinstance(raw, str | bytes) or not isinstance(raw, Sequence):
        raise ValueError("`beats` must be a list of {text, cue} maps")
    if not raw:
        raise ValueError("`beats` must have at least one beat")
    if len(raw) > MAX_BEATS:
        raise ValueError(f"`beats` supports at most {MAX_BEATS} beats, got {len(raw)}")
    if visual not in {"typographic", "footage"} or (visual == "typographic" and layout == "ledger"):
        raise ValueError("`beats` work on typographic (not ledger) and footage scenes")
    big_stat = visual == "typographic" and layout == "big_stat"
    beats: list[Beat] = []
    for position, item in enumerate(raw, 1):
        where = f"beat {position}"
        if not isinstance(item, Mapping):
            raise ValueError(f"{where} must be a map with `text` and `cue`")
        unknown = sorted(str(key) for key in item if key not in _KEYS)
        if unknown:
            raise ValueError(
                f"{where} has unknown key(s) {unknown}; use `text`, `sub`, `cue`, `until`, "
                "`place` and `style` (quote values that contain commas)"
            )
        text = _text(item.get("text"), f"{where} `text`", required=True)
        cue = _text(item.get("cue"), f"{where} `cue`", required=True)
        sub = _text(item.get("sub"), f"{where} `sub`", required=False)
        until = _text(item.get("until"), f"{where} `until`", required=False)
        style = _text(item.get("style"), f"{where} `style`", required=False) or "pill"
        if style not in STYLES:
            raise ValueError(f"{where} `style` must be one of {list(STYLES)}, got {style!r}")
        place = _text(item.get("place"), f"{where} `place`", required=False) or default_place(
            visual, layout, has_calc
        )
        if place not in PLACES:
            raise ValueError(f"{where} `place` must be one of {list(PLACES)}, got {place!r}")
        if place == "below_headline" and not big_stat:
            raise ValueError(f"{where}: `place: below_headline` needs a big_stat scene")
        if place == "under_calc" and not has_calc:
            raise ValueError(f"{where}: `place: under_calc` needs a `calc` card in the scene")
        if place == "top_band" and big_stat and align != "top":
            raise ValueError(f"{where}: `place: top_band` on a big_stat needs `align: top`")
        if style == "counter" and counter_values(text) is None:
            raise ValueError(f"{where}: a counter's `text` must read like `₹2 → ₹17.58`")
        beats.append(Beat(text=text, cue=cue, sub=sub, until=until, place=place, style=style))
    return tuple(beats)


def scene_beats(scene: Mapping[str, Any]) -> tuple[Beat, ...]:
    """Parse a plan scene's ``props.beats`` against its own type, layout and calc."""
    props = scene.get("props") or {}
    visual = str(scene.get("type") or scene.get("visual") or "")
    return parse_beats(
        props.get("beats"),
        visual=visual,
        layout=str(props.get("layout") or ""),
        has_calc=bool(props.get("calc")),
        align=str(props.get("align") or "").strip().lower(),
    )


# ---------------------------------------------------------------------------
# Timing
# ---------------------------------------------------------------------------


def beat_times(beats: Sequence[Beat], words: Sequence[Mapping[str, Any]]) -> dict[int, float]:
    """``{position: seconds}`` for every beat whose cue resolves, in listed order."""
    if not beats or not words:
        return {}
    cues = {str(position): beat.cue for position, beat in enumerate(beats)}
    return {int(key): t for key, t in resolve_cues_ordered(words, cues, lead=0.0).items()}


def beat_windows(
    beats: Sequence[Beat], words: Sequence[Mapping[str, Any]], seconds: float
) -> list[BeatWindow]:
    """The on-screen window of every beat that resolves and holds long enough."""
    times = beat_times(beats, words)
    windows: list[BeatWindow] = []
    for position, beat in enumerate(beats):
        start = times.get(position)
        if start is None or start >= seconds:
            continue
        end = seconds
        if beat.until:
            until = find_cue(words, beat.until, after=start + 1e-3)
            if until is not None:
                end = min(end, until)
        for later in range(position + 1, len(beats)):
            other = beats[later]
            if other.place != beat.place or later not in times:
                continue
            if beat.style == "tag" and other.style == "tag":
                continue  # tags in one place stay together in a row
            end = min(end, max(start, times[later]))
            break
        if end - start >= MIN_BEAT_SECONDS:
            windows.append(BeatWindow(position=position, beat=beat, start=start, end=end))
    return windows


def beat_cue_problems(beats: Sequence[Beat], words: Sequence[Mapping[str, Any]]) -> list[str]:
    """Beat cues the narration never speaks (in order), and unspoken ``until`` phrases."""
    times = beat_times(beats, words)
    problems: list[str] = []
    for position, beat in enumerate(beats):
        start = times.get(position)
        if start is None:
            spoken = bool(words) and find_cue(words, beat.cue) is not None
            problems.append(f"beat {beat.cue!r}" + (" (out of order)" if spoken else ""))
            continue
        if beat.until and find_cue(words, beat.until, after=start + 1e-3) is None:
            problems.append(f"beat until {beat.until!r}")
    return problems


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------


def unit(width: int, height: int) -> float:
    """Type scale: 1.0 at a 1080 px short side, so portrait text is not shrunk."""
    return max(0.5, min(width, height) / 1080.0)


def tally_rect(width: int, height: int) -> Box:
    """The tally chip's rect, as ``adapters.from_scene_plan`` places it."""
    return round(width * 0.04), round(height * 0.06), round(width * 0.3), round(height * 0.16)


def progress_rect(width: int, height: int, rows: int) -> Box:
    """The progress strip's rect under the tally chip (``from_scene_plan``)."""
    tally_bottom = round(height * 0.06) + round(height * 0.16)
    strip_unit = max(0.5, width / 1920.0)
    panel_h = round((24 + 38.5 * rows - 6) * strip_unit)
    return round(width * 0.04), tally_bottom + round(height * 0.01), round(width * 0.24), panel_h


def calc_rect(width: int, height: int) -> Box:
    """The calc card's rect, top right (``from_scene_plan``)."""
    card_w, card_h = round(width * 0.44), round(height * 0.4)
    return width - round(width * 0.04) - card_w, round(height * 0.06), card_w, card_h


@dataclass(frozen=True)
class Zones:
    """What a scene already shows that a beat must stay clear of."""

    tally: Box | None = None
    progress: Box | None = None
    calc: Box | None = None

    def boxes(self) -> list[Box]:
        return [box for box in (self.tally, self.progress, self.calc) if box is not None]


def scene_zones(scene: Mapping[str, Any], width: int, height: int) -> Zones:
    props = scene.get("props") or {}
    progress = props.get("progress")
    rows = 0
    if isinstance(progress, Mapping) and isinstance(progress.get("items"), Sequence):
        rows = len(progress["items"])
    return Zones(
        tally=tally_rect(width, height) if props.get("tally") is not None else None,
        progress=progress_rect(width, height, rows) if rows else None,
        calc=calc_rect(width, height) if props.get("calc") else None,
    )


def intersects(a: Box, b: Box) -> bool:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


def _bottom_limit(width: int, height: int) -> int:
    sx, sy, sw, sh = safe_box(width, height)
    return min(sy + sh, content_bottom(width, height))


def beat_height(width: int, height: int) -> int:
    return round(170 * unit(width, height))


def _fits(
    rect: Box, width: int, height: int, zones: Zones, *, min_w: int, end_window: bool
) -> bool:
    sx, sy, sw, sh = safe_box(width, height)
    x, y, w, h = rect
    if w < min_w or h < round(90 * unit(width, height)):
        return False
    if x < sx or y < sy or x + w > sx + sw or y + h > _bottom_limit(width, height):
        return False
    if any(intersects(rect, box) for box in zones.boxes()):
        return False
    return not (end_window and (x >= width // 2 or x + w > width // 2 + 1))


def _top_band_rect(width: int, height: int, zones: Zones, *, end_window: bool) -> Box | None:
    """Inside the top 40%: under the tally/progress, else beside them at the top.

    Always left of the calc card and, in the end-screen window, of the centre.
    """
    sx, sy, sw, _sh = safe_box(width, height)
    gap = round(height * 0.015)
    limit = round(height * TOP_BAND_LIMIT)
    h = beat_height(width, height)
    x1 = sx + sw
    if zones.calc is not None:
        x1 = min(x1, zones.calc[0] - gap)
    if end_window:
        x1 = min(x1, width // 2)
    left = [box for box in (zones.tally, zones.progress) if box is not None]
    under_y = max([sy, *(box[1] + box[3] + gap for box in left)])
    beside_x = max([sx, *(box[0] + box[2] + gap for box in left)])
    candidates = [
        ((sx, under_y, x1 - sx, min(h, limit - under_y)), round(width * 0.2)),
        ((beside_x, sy, x1 - beside_x, min(h, limit - sy)), round(width * 0.14)),
    ]
    for rect, min_w in candidates:
        if _fits(rect, width, height, zones, min_w=min_w, end_window=end_window):
            return rect
    return None


def beat_rect(
    place: str,
    width: int,
    height: int,
    zones: Zones,
    *,
    end_window: bool = False,
) -> Box | None:
    """The overlay rect for ``place``; ``None`` when it cannot sit clear of everything.

    ``end_window`` means the beat is on screen during the film's last
    :data:`END_SCREEN_SECONDS`, so the rect must keep to the left half.
    """
    sx, sy, sw, sh = safe_box(width, height)
    right = sx + sw
    bottom = _bottom_limit(width, height)
    gap = round(height * 0.015)
    h = beat_height(width, height)
    portrait = height > width
    w = round(sw * 0.9) if portrait else round(width * 0.42)
    half = width // 2
    if place in {"bottom_left", "bottom_right"}:
        y = bottom - gap - h
        x = right - w if place == "bottom_right" and not end_window else sx
        if end_window:
            w = min(w, half - x)
        rect: Box = (x, y, w, h)
    elif place == "under_calc":
        if zones.calc is None:
            return None
        cx, cy, cw, ch = zones.calc
        y = cy + ch + gap
        x = sx if end_window else max(cx, sx)
        w = min(cw, (half - x) if end_window else right - x)
        h = min(h, bottom - y)
        rect = (x, y, w, h)
    elif place == "top_band":
        return _top_band_rect(width, height, zones, end_window=end_window)
    else:
        return None
    x, y, w, h = rect
    if w < round(width * 0.2) or h < round(90 * unit(width, height)):
        return None
    if x < sx or y < sy or x + w > right or y + h > bottom:
        return None
    if any(intersects(rect, box) for box in zones.boxes()):
        return None
    if end_window and x >= half:
        return None
    return rect


# ---------------------------------------------------------------------------
# Markup
# ---------------------------------------------------------------------------


def _percent(t: float, total: float) -> str:
    return f"{100.0 * t / total:.3f}%"


def _beat_keyframes(name: str, style: str, duration: float, u: float) -> str:
    in_s = min(STAMP_POP_SECONDS if style == "stamp" else BEAT_IN_SECONDS, duration / 3)
    out_s = min(BEAT_OUT_SECONDS, duration / 4)
    if style == "stamp":
        hidden = f"opacity: 0; transform: rotate({STAMP_TILT_DEG}deg) scale(1.12);"
        shown = f"opacity: 1; transform: rotate({STAMP_TILT_DEG}deg) scale(1);"
        gone = f"opacity: 0; transform: rotate({STAMP_TILT_DEG}deg) scale(1);"
    else:
        hidden = f"opacity: 0; transform: translateY({BEAT_RISE_PX * u:.0f}px);"
        shown = "opacity: 1; transform: none;"
        gone = "opacity: 0; transform: none;"
    return (
        f"      @keyframes {name} {{ 0% {{ {hidden} }}\n"
        f"        {_percent(in_s, duration)}, {_percent(duration - out_s, duration)} "
        f"{{ {shown} }}\n"
        f"        100% {{ {gone} }} }}\n"
    )


def _counter_markup(beat: Beat, uid: str, offset: float) -> tuple[str, str]:
    """Stepped number spans revealed with ``visibility`` (never opacity)."""
    from video_editor_core.typographic_scenes import indian_number

    values = counter_values(beat.text)
    assert values is not None  # parse_beats guaranteed it
    a, b, prefix, suffix, places = values
    texts: list[str] = []
    for k in range(COUNTER_STEPS + 1):
        progress = 1 - (1 - k / COUNTER_STEPS) ** 2  # ease-out
        text = f"{prefix}{indian_number(a + (b - a) * progress, places)}{suffix}"
        if not texts or texts[-1] != text:
            texts.append(text)
    count = len(texts)
    spans: list[str] = []
    for k, text in enumerate(texts):
        on = offset + 0.1 + COUNTER_SECONDS * k / max(1, count - 1)
        anim = [] if k == 0 else [f"beat_on_{uid} 0.001s step-end {on:.3f}s both"]
        if k < count - 1:
            off = offset + 0.1 + COUNTER_SECONDS * (k + 1) / max(1, count - 1)
            anim.append(f"beat_off_{uid} 0.001s step-end {off:.3f}s forwards")
        style = f' style="animation: {", ".join(anim)}"' if anim else ""
        spans.append(f'<span class="beat-step"{style}>{html.escape(text)}</span>')
    css = (
        f"      @keyframes beat_on_{uid} {{ from {{ visibility: hidden; }} "
        "to { visibility: visible; } }\n"
        f"      @keyframes beat_off_{uid} {{ from {{ visibility: visible; }} "
        "to { visibility: hidden; } }\n"
    )
    return f'<span class="beat-count">{"".join(spans)}</span>', css


def _beat_markup(window: BeatWindow, uid: str, t0: float, u: float) -> tuple[str, str]:
    beat = window.beat
    name = f"beat_{uid}_{window.position}"
    duration = max(0.05, window.end - window.start)
    delay = max(0.0, window.start - t0)
    css = _beat_keyframes(name, beat.style, duration, u)
    if beat.style == "counter":
        main, count_css = _counter_markup(beat, f"{uid}_{window.position}", delay)
        css += count_css
    else:
        main = html.escape(beat.text)
    sub = f'<span class="beat-sub">{html.escape(beat.sub)}</span>' if beat.sub else ""
    markup = (
        f'<div class="beat beat-{beat.style}" data-beat-cue="{html.escape(beat.cue)}" '
        f'style="animation: {name} {duration:.3f}s linear {delay:.3f}s both">'
        f'<span class="beat-text">{main}</span>{sub}</div>'
    )
    return markup, css


def _groups(windows: Sequence[BeatWindow]) -> list[list[BeatWindow]]:
    """Consecutive tags in one place form one row; every other beat is its own group."""
    groups: list[list[BeatWindow]] = []
    for window in windows:
        if (
            groups
            and window.beat.style == "tag"
            and groups[-1][-1].beat.style == "tag"
            and groups[-1][-1].end >= window.start
        ):
            groups[-1].append(window)
        else:
            groups.append([window])
    return groups


def render_beats(
    windows: Sequence[BeatWindow],
    *,
    uid: str,
    width: int,
    height: int,
    t0: float = 0.0,
    align: str = "start",
    justify: str = "start",
) -> tuple[str, str]:
    """Markup and CSS for one place's beats; delays are relative to ``t0``.

    All groups share one grid cell, so the box never changes size as beats
    replace each other. Wrappers are static; only ``.beat`` elements animate.
    """
    u = unit(width, height)
    css_parts = [
        f"      .beats-{uid} {{ box-sizing: border-box; width: 100%; height: 100%;\n"
        f"        display: grid; align-items: {align}; justify-items: {justify}; }}\n"
        f"      .beats-{uid} > .beat-group {{ grid-area: 1 / 1; display: flex;\n"
        f"        flex-wrap: wrap; gap: {12 * u:.0f}px; max-width: 100%;\n"
        f"        justify-content: {'flex-end' if justify == 'end' else 'flex-start'};\n"
        f"        align-items: {'flex-end' if align == 'end' else 'flex-start'}; }}\n"
        f"      .beats-{uid} .beat {{ box-sizing: border-box; opacity: 0; max-width: 100%;\n"
        "        display: inline-flex; flex-direction: column; align-items: flex-start;\n"
        f"        font-family: {font_stack(None)}; color: {INK}; white-space: normal;\n"
        "        overflow-wrap: anywhere; text-align: left; }\n"
        f"      .beats-{uid} .beat-pill, .beats-{uid} .beat-counter {{ background: {CREAM};\n"
        f"        border-radius: {28 * u:.0f}px; padding: {12 * u:.0f}px {30 * u:.0f}px;\n"
        f"        font-size: {44 * u:.0f}px; font-weight: 800; line-height: 1.2;\n"
        f"        box-shadow: 0 {5 * u:.0f}px {18 * u:.0f}px rgba(0, 0, 0, 0.28); }}\n"
        f"      .beats-{uid} .beat-tag {{ background: {CREAM};\n"
        f"        border: {max(1, round(2 * u))}px solid {INK}; border-radius: {12 * u:.0f}px;\n"
        f"        padding: {8 * u:.0f}px {18 * u:.0f}px; font-size: {32 * u:.0f}px;\n"
        "        font-weight: 700; line-height: 1.2; }\n"
        f"      .beats-{uid} .beat-stamp {{ color: {INK_RED}; background: rgba(255, 244, 222, 0.92);\n"
        f"        border: {max(2, round(5 * u))}px solid {INK_RED}; border-radius: {10 * u:.0f}px;\n"
        f"        padding: {14 * u:.0f}px {22 * u:.0f}px; font-size: {52 * u:.0f}px;\n"
        "        font-weight: 900; line-height: 1.4; letter-spacing: 0.04em; }\n"
        f"      .beats-{uid} .beat-sub {{ font-size: {30 * u:.0f}px; font-weight: 600;\n"
        f"        line-height: 1.25; color: {MUTED}; margin-top: {4 * u:.0f}px; }}\n"
        f"      .beats-{uid} .beat-stamp .beat-sub {{ color: {INK_RED}; }}\n"
        f"      .beats-{uid} .beat-count {{ display: inline-grid;\n"
        "        font-variant-numeric: tabular-nums; }\n"
        f"      .beats-{uid} .beat-step {{ grid-area: 1 / 1; }}\n"
        f"      .beats-{uid} .beat-step:not(:first-child) {{ visibility: hidden; }}\n"
    ]
    groups_html: list[str] = []
    for group in _groups(windows):
        pieces: list[str] = []
        for window in group:
            markup, css = _beat_markup(window, uid, t0, u)
            pieces.append(markup)
            css_parts.append(css)
        groups_html.append(f'<div class="beat-group">{"".join(pieces)}</div>')
    return f'<div class="beats beats-{uid}">{"".join(groups_html)}</div>', "".join(css_parts)


# ---------------------------------------------------------------------------
# Per-scene plan
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BeatOverlay:
    """One place's overlay layer: rect, scene-relative window, markup and CSS."""

    place: str
    rect: Box
    start: float
    end: float
    markup: str
    css: str


@dataclass(frozen=True)
class BeatPlan:
    """Everything a scene's beats add: an in-stage slot, stage limits, overlays."""

    slot_html: str = ""
    slot_css: str = ""
    #: Big/typographic stage confinement as CSS for ``.typo-{index} .typo-stage``.
    stage_top: int | None = None
    stage_bottom: int | None = None
    overlays: list[BeatOverlay] = field(default_factory=list)
    dropped: list[str] = field(default_factory=list)


def _clear_of_overlays(
    rect: Box,
    overlays: Sequence[BeatOverlay],
    width: int,
    height: int,
    zones: Zones,
    start: float,
    end: float,
) -> Box | None:
    """``rect``, lifted above any overlay it would cover while both show; else ``None``.

    In the end-screen window ``bottom_right`` moves to the left half and can land
    on ``bottom_left``; the later place stacks above it.
    """
    gap = round(height * 0.015)
    x, y, w, h = rect
    for _ in range(len(overlays) + 1):
        hits = [
            o
            for o in overlays
            if o.start < end and start < o.end and intersects((x, y, w, h), o.rect)
        ]
        if not hits:
            moved = (x, y, w, h)
            return moved if _fits(moved, width, height, zones, min_w=1, end_window=False) else None
        y = min(o.rect[1] for o in hits) - gap - h
    return None


def plan_scene_beats(
    scene: Mapping[str, Any],
    *,
    index: int,
    seconds: float,
    width: int,
    height: int,
    words: Sequence[Mapping[str, Any]],
    end_window_from: float | None = None,
) -> BeatPlan:
    """Lay out a scene's beats. ``end_window_from`` is the scene-relative second
    the film's end-screen window opens (``None`` when it does not reach this scene).
    Malformed beats or unresolved cues degrade to fewer beats, never an error.
    """
    try:
        beats = scene_beats(scene)
    except ValueError as exc:
        return BeatPlan(dropped=[f"beats unreadable: {exc}"])
    if not beats:
        return BeatPlan()
    props = scene.get("props") or {}
    big_stat = (scene.get("type") or scene.get("visual")) == "typographic" and (
        props.get("layout") == "big_stat"
    )
    windows = beat_windows(beats, words, seconds)
    dropped = [
        f"beat {beat.cue!r} did not resolve"
        for position, beat in enumerate(beats)
        if position not in {w.position for w in windows}
    ]
    zones = scene_zones(scene, width, height)
    gap = round(height * 0.015)
    slot_html = slot_css = ""
    stage_top: int | None = None
    stage_bottom: int | None = None
    overlays: list[BeatOverlay] = []

    places = [place for place in PLACES if any(w.beat.place == place for w in windows)]
    for place in places:
        group = [w for w in windows if w.beat.place == place]
        if big_stat and place in SLOT_PLACES:
            markup, css = render_beats(
                group,
                uid=f"{index}s",
                width=width,
                height=height,
                align="start",
                justify="start" if place == "top_band" else "center",
            )
            slot_html += markup
            slot_css += css
            continue
        start = min(w.start for w in group)
        end = max(w.end for w in group)
        end_window = end_window_from is not None and end > end_window_from
        rect = beat_rect(place, width, height, zones, end_window=end_window)
        if rect is not None:
            rect = _clear_of_overlays(rect, overlays, width, height, zones, start, end)
        if rect is None:
            dropped.extend(f"beat {w.beat.cue!r}: no room at {place}" for w in group)
            continue
        markup, css = render_beats(
            group,
            uid=f"{index}{place[:2]}{place[-1]}",
            width=width,
            height=height,
            t0=start,
            align="start" if place in {"top_band", "under_calc"} else "end",
            justify="end" if place == "bottom_right" and rect[0] > width // 2 else "start",
        )
        overlays.append(BeatOverlay(place, rect, start, end, markup, css))
        # ``beats_overlay: true`` (scene) keeps the chart full size: the author has
        # checked the beats sit in empty space (frames + text_overflow verify it).
        # Without it a small bottom tag shrank a waterfall to ~55% (Swiggy v7).
        if (scene.get("type") or scene.get("visual")) == "typographic" and not props.get(
            "beats_overlay"
        ):
            if place == "top_band":
                stage_top = max(stage_top or 0, rect[1] + rect[3] + gap)
            else:
                stage_bottom = max(stage_bottom or 0, height - rect[1] + gap)
    if slot_html:
        slot_html = (
            f'<div class="typo-beat-slot" style="min-height:{beat_height(width, height)}px">'
            f"{slot_html}</div>"
        )
        slot_css += (
            f"      .typo-{index} .typo-beat-slot {{ flex: none; width: 100%;\n"
            "        display: grid; }\n"
        )
    return BeatPlan(
        slot_html=slot_html,
        slot_css=slot_css,
        stage_top=stage_top,
        stage_bottom=stage_bottom,
        overlays=overlays,
        dropped=dropped,
    )


def stage_css(index: int, plan: BeatPlan, *, align_top: bool) -> str:
    """CSS confining the typographic stage clear of overlay beats (and the slot)."""
    rules: list[str] = []
    if plan.stage_top is not None:
        rules.append(f"top: {plan.stage_top}px;")
    if plan.stage_bottom is not None and not align_top:
        rules.append(f"bottom: {plan.stage_bottom}px;")
    if align_top and plan.slot_html:
        # The in-flow top band must stay inside the top 40% with the headline.
        rules.append(f"bottom: {100.0 * (1.0 - TOP_BAND_LIMIT):.1f}%;")
    if not rules:
        return ""
    return f"      .typo-{index} .typo-stage {{ {' '.join(rules)} }}\n"
