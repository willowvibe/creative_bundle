"""Row, bar and headline icons in two looks.

``line`` (the default) is the vendored Lucide set (ISC licence, see
``lucide/LICENSE``). The SVG files keep their licence comment on disk;
:func:`icon_svg` strips it and returns an inline ``<svg>`` that takes its colour
from CSS ``color`` (every Lucide stroke is ``currentColor``), so a scene can tint
an icon with the design's accent without editing the file.

``sticker`` is the DeveeKitchen set in ``sticker/``: 64x64 flat-colour drawings
with a white keyline (the ``sk-key`` group, a white back copy stroked 7 units)
and the colours baked in. They ignore ``color`` and carry their own drop shadow
from the stylesheet. The people names ``farmer``, ``helper`` and ``plucker`` also
exist in the line set as aliases (``user``, ``hand-helping``, ``sprout``), so
a script can switch ``icon_style`` without renaming icons.

:func:`icon_html` wraps either look in the animated shell (pop, drawn-in, idle
loops, coin, pulse); the CSS that drives it is :func:`icon_motion_css`. Every
animation is a CSS keyframe whose start comes from the ``--d`` custom property
of the item that holds the icon (its resolved cue time), so it is seekable.
"""

from __future__ import annotations

import re
from functools import cache
from pathlib import Path

ICON_DIR = Path(__file__).resolve().parent / "lucide"
STICKER_DIR = Path(__file__).resolve().parent / "sticker"

ICON_STYLES = ("line", "sticker")

#: Sticker people that need a line-mode stand-in.
LINE_ALIASES = {"farmer": "user", "helper": "hand-helping", "plucker": "sprout"}

#: The idle loop each sticker (or its line stand-in) runs once it has popped in.
IDLE_LOOPS = {
    "tea-glass": "steam",
    "lpg-cylinder": "flame",
    "leaf": "sway",
    "plucker": "sway",
    "sugarcane": "sway",
    "truck": "bob",
    "farmer": "breathe",
    "helper": "breathe",
}

#: Seconds after an item appears that its coin starts to fall, how long the
#: coin's whole fall-bounce-vanish takes, and the share of that it lands at.
COIN_DELAY_SECONDS = 0.3
COIN_SECONDS = 0.7
COIN_LAND_FRACTION = 0.36
COIN_LAND_SECONDS = COIN_SECONDS * COIN_LAND_FRACTION
#: The cue pulse (scale and ring) starts this long after the pop begins.
PULSE_DELAY_SECONDS = 0.4
POP_SECONDS = 0.45
DRAW_SECONDS = 0.5

_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_SVG_OPEN = re.compile(r"<svg\b[^>]*>", re.DOTALL)
_NAME = re.compile(r"[a-z0-9][a-z0-9-]*")
_SHAPE = re.compile(r"<(path|circle|rect|line|polyline|polygon|ellipse)\b")


class IconError(ValueError):
    """An icon name with no file in the chosen set."""


def check_style(style: str) -> str:
    """``style`` normalised, or an :class:`IconError` naming the two looks."""
    key = str(style or "line").strip().lower()
    if key not in ICON_STYLES:
        raise IconError(f"icon_style must be one of {list(ICON_STYLES)}, got {style!r}")
    return key


def icon_names(style: str = "line") -> list[str]:
    """Names in the ``style`` set, sorted."""
    if check_style(style) == "sticker":
        return sorted(path.stem for path in STICKER_DIR.glob("*.svg"))
    return sorted({path.stem for path in ICON_DIR.glob("*.svg")} | set(LINE_ALIASES))


def _key(name: str, style: str) -> str:
    key = str(name or "").strip().lower()
    known = icon_names(style)
    if not _NAME.fullmatch(key) or key not in known:
        label = "" if style == "line" else f" ({style} style)"
        raise IconError(f"unknown icon {name!r}{label}; available icons: {', '.join(known)}")
    return key


@cache
def _load_line(name: str, motion: bool) -> str:
    raw = (ICON_DIR / f"{LINE_ALIASES.get(name, name)}.svg").read_text(encoding="utf-8")
    raw = _COMMENT.sub("", raw).strip()
    opening = _SVG_OPEN.search(raw)
    if opening is None:
        raise IconError(f"icon {name!r} is not an SVG file")
    viewbox = re.search(r'viewBox="([^"]+)"', opening.group(0))
    box = viewbox.group(1) if viewbox else "0 0 24 24"
    cls = "typo-icon-svg is-line-motion" if motion else "typo-icon-svg"
    head = (
        f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="{box}" '
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true" focusable="false">'
    )
    body = re.sub(r"\s+", " ", raw[opening.end() :]).strip()
    if motion:
        body = _SHAPE.sub(r'<\1 pathLength="1"', body)
    return head + body


@cache
def _load_sticker(name: str) -> str:
    raw = (STICKER_DIR / f"{name}.svg").read_text(encoding="utf-8")
    raw = _COMMENT.sub("", raw).strip()
    opening = _SVG_OPEN.search(raw)
    if opening is None:
        raise IconError(f"icon {name!r} is not an SVG file")
    head = (
        f'<svg class="typo-icon-svg is-sticker sk-{name}" xmlns="http://www.w3.org/2000/svg" '
        'viewBox="0 0 64 64" overflow="visible" aria-hidden="true" focusable="false">'
    )
    return head + re.sub(r">\s+<", "><", raw[opening.end() :]).strip()


def icon_svg(name: str, style: str = "line", *, motion: bool = False) -> str:
    """The inline SVG for ``name`` in ``style``; an unknown name lists the available ones.

    ``motion`` only matters for the line look: it tags every stroke so the
    stylesheet can draw it on.
    """
    style = check_style(style)
    key = _key(name, style)
    return _load_sticker(key) if style == "sticker" else _load_line(key, bool(motion))


def icon_loop(name: str) -> str:
    """The idle loop of ``name`` (``steam``, ``flame``, ``sway``, ``bob``, ``breathe``) or ``""``."""
    return IDLE_LOOPS.get(str(name or "").strip().lower(), "")


def icon_html(
    name: str,
    style: str = "line",
    *,
    motion: bool = False,
    pulse: bool = False,
    coin: bool = False,
) -> str:
    """The icon inside its animated shell, or the bare SVG when ``motion`` is off.

    ``pulse`` adds the cue pulse (scale and a red ring); ``coin`` adds the gold
    coin that drops into the icon. The coin carries ``data-coin="1"`` until the
    renderer, which knows the item's reveal time, swaps in ``data-coin-at``.
    """
    style = check_style(style)
    key = _key(name, style)
    if not motion:
        return icon_svg(key, style)
    classes = ["sk-ico", f"sk-style-{style}"]
    loop = icon_loop(key)
    if loop:
        classes.append(f"sk-has-{loop}")
    if pulse:
        classes.append("sk-has-pulse")
    if coin:
        classes.append("sk-has-coin")
    ring = '<span class="sk-ring"></span>' if pulse else ""
    coin_html = ""
    if coin:
        coin_html = (
            '<span class="sk-coin" data-coin="1"><span class="sk-coin-body">'
            f"{_load_sticker('indian-rupee')}</span></span>"
        )
    return (
        f'<span class="{" ".join(classes)}">{ring}'
        '<span class="sk-pop"><span class="sk-catch"><span class="sk-pulse">'
        f'<span class="sk-loop">{icon_svg(key, style, motion=True)}</span>'
        f"</span></span></span>{coin_html}</span>"
    )


def icon_sticker_css(scope: str) -> str:
    """The sticker drop shadow, scaled to the icon (``--ico`` is its size, ``1em`` by default)."""
    return (
        f"      {scope} svg.is-sticker {{ overflow: visible;\n"
        "        filter: drop-shadow(0 calc(var(--ico, 1em) * 0.043) 0 rgba(30, 26, 23, 0.16)); }\n"
    )


def icon_motion_css(scope: str, key: str, *, ring_px: float = 4.0) -> str:
    """The keyframes and rules for :func:`icon_html` icons under ``scope``.

    ``key`` makes the keyframe names unique per scene. Every ``animation-delay``
    reads ``--d`` (the item's reveal time), or ``--cs`` for a coin whose start
    is set per icon, so the motion follows the cue that revealed the item.
    """
    s = scope
    k = key
    pop = f"{POP_SECONDS:.2f}s cubic-bezier(.34,1.56,.64,1)"
    pulse_at = f"calc(var(--d, 0s) + {PULSE_DELAY_SECONDS:.2f}s)"
    coin_at = f"var(--cs, calc(var(--d, 0s) + {COIN_DELAY_SECONDS:.2f}s))"
    return (
        # Shell: every wrapper fills the icon box; the animations never share an element.
        f"      {s} .sk-ico {{ position: relative; display: block; width: 100%; height: 100%; }}\n"
        f"      {s} .sk-pop, {s} .sk-catch, {s} .sk-pulse, {s} .sk-loop {{ display: block;\n"
        "        width: 100%; height: 100%; }\n"
        f"      {s} .sk-ico svg {{ display: block; width: 100%; height: 100%; overflow: visible; }}\n"
        # (1) Pop entrance.
        f"      @keyframes sk_pop_{k} {{\n"
        "        0% { transform: scale(0) rotate(-14deg); }\n"
        "        55% { transform: scale(1.14) rotate(3deg); }\n"
        "        100% { transform: scale(1) rotate(0deg); } }\n"
        f"      {s} .sk-pop {{ transform-origin: 50% 100%;\n"
        f"        animation: sk_pop_{k} {pop} var(--d, 0s) both; }}\n"
        # (2) Drawn in: the keyline traces, the colour follows just behind it.
        f"      @keyframes sk_draw_{k} {{\n"
        "        from { stroke-dashoffset: 1; fill-opacity: 0; }\n"
        "        60% { fill-opacity: 0; }\n"
        "        to { stroke-dashoffset: 0; fill-opacity: 1; } }\n"
        f"      @keyframes sk_fade_{k} {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}\n"
        f"      {s} .sk-pop .sk-key > * {{ stroke-dasharray: 1 2;\n"
        f"        animation: sk_draw_{k} {DRAW_SECONDS:.2f}s ease-out var(--d, 0s) both; }}\n"
        f"      {s} .sk-pop .sk-art {{\n"
        f"        animation: sk_fade_{k} 0.35s ease-out calc(var(--d, 0s) + 0.15s) both; }}\n"
        # Line look: strokes draw on (every shape carries pathLength 1).
        f"      @keyframes sk_ldraw_{k} {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}\n"
        f"      {s} .sk-pop .is-line-motion :is(path, circle, rect, line, polyline, polygon, ellipse) {{\n"
        f"        stroke-dasharray: 1 2; animation: sk_ldraw_{k} 0.6s ease-out var(--d, 0s) both; }}\n"
        # (3) Idle loops, running for the whole scene and seekable at any time.
        f"      @keyframes sk_sway_{k} {{ 0%, 100% {{ transform: rotate(-7deg); }}\n"
        "        50% { transform: rotate(7deg); } }\n"
        f"      @keyframes sk_breathe_{k} {{ 0%, 100% {{ transform: scale(1); }}\n"
        "        50% { transform: scale(1.025); } }\n"
        f"      @keyframes sk_bob_{k} {{ 0%, 100% {{ transform: translateY(0); }}\n"
        "        50% { transform: translateY(-3%); } }\n"
        f"      @keyframes sk_steam_{k} {{ 0% {{ transform: translateY(5px); opacity: 0; }}\n"
        "        40% { opacity: 0.9; } 100% { transform: translateY(-9px); opacity: 0; } }\n"
        f"      @keyframes sk_flick_{k} {{ from {{ transform: scale(1.06, 0.86); }}\n"
        "        to { transform: scale(0.94, 1.12); } }\n"
        f"      {s} .sk-has-sway .sk-loop {{ transform-origin: 50% 95%;\n"
        f"        animation: sk_sway_{k} 2.4s ease-in-out infinite; }}\n"
        f"      {s} .sk-has-breathe .sk-loop {{ transform-origin: 50% 100%;\n"
        f"        animation: sk_breathe_{k} 3.6s ease-in-out infinite; }}\n"
        f"      {s} .sk-has-bob .sk-loop {{ animation: sk_bob_{k} 1.1s ease-in-out infinite; }}\n"
        f"      {s} .sk-steam path {{ opacity: 0; animation: sk_steam_{k} 2.2s ease-in-out infinite; }}\n"
        f"      {s} .sk-steam path:nth-child(2) {{ animation-delay: -0.7s; }}\n"
        f"      {s} .sk-steam path:nth-child(3) {{ animation-delay: -1.4s; }}\n"
        f"      {s} .sk-flame-in {{ transform-box: fill-box; transform-origin: 50% 100%;\n"
        f"        animation: sk_flick_{k} 0.35s ease-in-out infinite alternate; }}\n"
        # (4) Coin drop: falls into the icon, bounces once, the icon squashes on landing.
        f"      {s} .sk-coin {{ position: absolute; left: 26%; top: 2%; width: 48%; height: 48%;\n"
        "        z-index: 2; pointer-events: none; opacity: 0;\n"
        f"        animation: sk_coinvis_{k} {COIN_SECONDS:.2f}s linear {coin_at} both; }}\n"
        f"      @keyframes sk_coinvis_{k} {{ 0% {{ opacity: 0; }} 1% {{ opacity: 1; }}\n"
        "        88% { opacity: 1; } 100% { opacity: 0; } }\n"
        f"      {s} .sk-coin-body {{ display: block; width: 100%; height: 100%;\n"
        f"        animation: sk_coin_{k} {COIN_SECONDS:.2f}s linear {coin_at} both; }}\n"
        f"      @keyframes sk_coin_{k} {{\n"
        "        0% { transform: translateY(var(--cf, -190%)) scale(0.9); animation-timing-function: cubic-bezier(.5, 0, .75, 0); }\n"
        f"        {COIN_LAND_FRACTION * 100:.0f}% {{ transform: translateY(8%) scale(1);"
        " animation-timing-function: cubic-bezier(.2, .6, .4, 1); }\n"
        "        56% { transform: translateY(-34%) scale(1); animation-timing-function: cubic-bezier(.5, 0, .75, 0); }\n"
        "        76% { transform: translateY(8%) scale(1); }\n"
        "        100% { transform: translateY(8%) scale(0.45); } }\n"
        f"      {s} .sk-has-coin .sk-catch {{ transform-origin: 50% 100%;\n"
        f"        animation: sk_catch_{k} {COIN_SECONDS:.2f}s ease-out {coin_at} both; }}\n"
        f"      @keyframes sk_catch_{k} {{ 0%, {COIN_LAND_FRACTION * 100 - 1:.0f}% {{ transform: scale(1); }}\n"
        f"        {COIN_LAND_FRACTION * 100 + 6:.0f}% {{ transform: scale(1.1, 0.92); }}\n"
        f"        {COIN_LAND_FRACTION * 100 + 20:.0f}% {{ transform: scale(1); }}\n"
        "        76% { transform: scale(1); } 82% { transform: scale(1.04, 0.97); }\n"
        "        92%, 100% { transform: scale(1); } }\n"
        # (5) Pulse on the cue word: the icon swells, a red ring expands behind it.
        f"      @keyframes sk_pulse_{k} {{ 0%, 100% {{ transform: scale(1); }}\n"
        "        40% { transform: scale(1.16); } }\n"
        f"      {s} .sk-has-pulse .sk-pulse {{ transform-origin: 50% 55%;\n"
        f"        animation: sk_pulse_{k} 0.5s ease-in-out {pulse_at} both; }}\n"
        # A coin item pulses once the coin has landed, so the two never fight.
        f"      {s} .sk-has-coin .sk-pulse, {s} .sk-has-coin .sk-ring {{\n"
        f"        animation-delay: calc(var(--d, 0s) + {COIN_DELAY_SECONDS + COIN_LAND_SECONDS + 0.3:.2f}s); }}\n"
        f"      @keyframes sk_ring_{k} {{ 0% {{ transform: scale(0.7); opacity: 0; }}\n"
        "        12% { opacity: 0.85; } 100% { transform: scale(1.5); opacity: 0; } }\n"
        f"      {s} .sk-ring {{ position: absolute; left: 4%; top: 4%; width: 92%; height: 92%;\n"
        f"        box-sizing: border-box; border-radius: 50%; border: {ring_px:.1f}px solid #E0283F;\n"
        "        opacity: 0; transform-origin: 50% 55%;\n"
        f"        animation: sk_ring_{k} 0.8s ease-out {pulse_at} both; }}\n"
    )
