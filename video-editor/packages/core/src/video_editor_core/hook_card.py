"""The hook overlay: a headline panel over a scene's first seconds.

A scene may declare ``hook: {headline: ..., sub: ..., seconds: 3.0}`` or a
timed ``beats:`` list of up to four ``{at, headline, sub}`` lines. Each beat
shows from its ``at`` until the next beat's ``at`` (the last until ``seconds``).
The panel sits clear of the captions (bottom) and the tally chip (top left),
fades and slides in just after the cut and is gone again by ``seconds``.

Only the panel itself carries an animation (opacity and transform); its text
children are static. HyperFrames drops a child with its own opacity animation
inside an animated, clipped parent, so the whole card moves as one element.
Telugu text is drawn by Chrome from this markup, never by ffmpeg drawtext.
"""

from __future__ import annotations

import html
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from video_editor_core.fonts import font_stack

DEFAULT_HOOK_SECONDS = 3.0
MIN_HOOK_SECONDS = 1.0
MAX_HOOK_SECONDS = 12.0
MAX_HOOK_BEATS = 4

#: The card starts to appear this long after the cut, and takes this long to settle.
HOOK_IN_DELAY_SECONDS = 0.15
HOOK_IN_SECONDS = 0.4
#: It is fully gone ``seconds`` after the scene starts; the fade takes this long.
HOOK_OUT_SECONDS = 0.35

#: The caption highlight yellow.
ACCENT = "#FDB813"

_KEYS = frozenset({"headline", "sub", "seconds", "beats"})
_BEAT_KEYS = frozenset({"at", "headline", "sub"})


@dataclass(frozen=True)
class HookBeat:
    at: float
    headline: str
    sub: str = ""


@dataclass(frozen=True)
class Hook:
    headline: str
    sub: str = ""
    seconds: float = DEFAULT_HOOK_SECONDS
    beats: tuple[HookBeat, ...] = ()


def _parse_beats(raw: object, seconds: float) -> tuple[HookBeat, ...]:
    if isinstance(raw, str | bytes) or not isinstance(raw, Sequence):
        raise ValueError("hook `beats` must be a list of beats")
    if not raw:
        raise ValueError("hook `beats` must have at least one beat")
    if len(raw) > MAX_HOOK_BEATS:
        raise ValueError(f"hook supports at most {MAX_HOOK_BEATS} beats, got {len(raw)}")
    beats: list[HookBeat] = []
    previous: float | None = None
    for position, item in enumerate(raw, 1):
        if not isinstance(item, Mapping):
            raise ValueError(
                f"hook beat {position} must be a mapping with an `at` and `headline`"
            )
        unknown = sorted(str(key) for key in item if key not in _BEAT_KEYS)
        if unknown:
            raise ValueError(
                f"hook beat {position} has unknown key(s) {unknown}; "
                "use `at`, `headline` and `sub`"
            )
        at = item.get("at")
        if isinstance(at, bool) or not isinstance(at, int | float):
            raise ValueError(f"hook beat {position} `at` must be a number, got {at!r}")
        at = float(at)
        if at < 0:
            raise ValueError(f"hook beat {position} `at` must be >= 0, got {at:g}")
        if at >= seconds:
            raise ValueError(
                f"hook beat {position} `at` must be less than `seconds` ({seconds:g}), got {at:g}"
            )
        if previous is None:
            if at != 0:
                raise ValueError("hook beats must start at `at: 0`")
        elif at <= previous:
            raise ValueError(
                f"hook beat `at` values must strictly increase; beat {position} is "
                f"{at:g} after {previous:g}"
            )
        headline = str(item.get("headline") or "").strip()
        if not headline:
            raise ValueError(f"hook beat {position} needs a non-empty `headline`")
        beats.append(
            HookBeat(at=at, headline=headline, sub=str(item.get("sub") or "").strip())
        )
        previous = at
    return tuple(beats)


def parse_hook(raw: object) -> Hook | None:
    """Read a scene's ``hook`` prop; ``None`` when absent, ``ValueError`` when malformed."""
    if raw is None:
        return None
    if not isinstance(raw, Mapping):
        raise ValueError(f"hook must be a mapping with a `headline`, got {raw!r}")
    unknown = sorted(str(key) for key in raw if key not in _KEYS)
    if unknown:
        raise ValueError(
            f"hook has unknown key(s) {unknown}; use `headline`, `sub`, `seconds` and "
            "`beats` (quote values that contain commas)"
        )
    seconds = raw.get("seconds", DEFAULT_HOOK_SECONDS)
    if isinstance(seconds, bool) or not isinstance(seconds, int | float):
        raise ValueError(f"hook `seconds` must be a number, got {seconds!r}")
    if not MIN_HOOK_SECONDS <= seconds <= MAX_HOOK_SECONDS:
        raise ValueError(
            f"hook `seconds` must be between {MIN_HOOK_SECONDS:g} and {MAX_HOOK_SECONDS:g}, "
            f"got {seconds:g}"
        )
    if "beats" in raw:
        if "headline" in raw or "sub" in raw:
            raise ValueError(
                "hook cannot combine `beats` with a top-level `headline` or `sub`; "
                "put each beat's text inside `beats`"
            )
        return Hook(headline="", seconds=float(seconds), beats=_parse_beats(raw["beats"], float(seconds)))
    headline = str(raw.get("headline") or "").strip()
    if not headline:
        raise ValueError("hook needs a non-empty `headline`")
    return Hook(headline=headline, sub=str(raw.get("sub") or "").strip(), seconds=float(seconds))


def render_hook(
    hook: Hook, *, index: int, width: int, height: int | None = None
) -> tuple[str, str]:
    """Markup and CSS for one scene's hook card.

    Sizes scale from the frame's long side so a portrait Short reads as large as
    a landscape video: 1080x1920 and 1920x1080 both get ``unit`` 1.0.
    """
    long_side = height if height is not None and height > width else width
    unit = max(0.5, long_side / 1920.0)
    seconds = hook.seconds
    fade_in_end = HOOK_IN_DELAY_SECONDS + HOOK_IN_SECONDS

    def percent(t: float) -> str:
        return f"{100.0 * t / seconds:.3f}%"

    keyframes = (
        f"      @keyframes hook_{index} {{\n"
        f"        0%, {percent(HOOK_IN_DELAY_SECONDS)} {{ opacity: 0; transform: translateY({28 * unit:.0f}px); }}\n"
        f"        {percent(fade_in_end)}, {percent(seconds - HOOK_OUT_SECONDS)} "
        "{ opacity: 1; transform: none; }\n"
        "        100% { opacity: 0; transform: none; } }\n"
    )
    sub = f'<div class="hook-sub">{html.escape(hook.sub)}</div>' if hook.sub else ""
    # The wrapper is static and centres the animated panel in the layer rect.
    markup = (
        f'<div class="hook-wrap hook-wrap-{index}">'
        f'<div class="hook hook-{index}" style="animation: hook_{index} {seconds:.2f}s linear 0s both">'
        f'<div class="hook-headline">{html.escape(hook.headline)}</div>{sub}</div></div>'
    )
    css = (
        f"      .hook-wrap-{index} {{ width: 100%; height: 100%; display: flex;\n"
        "        align-items: center; justify-content: center; }\n"
        f"      .hook-{index} {{ box-sizing: border-box; width: 100%; opacity: 0;\n"
        "        display: flex; flex-direction: column; align-items: center;\n"
        f"        justify-content: center; text-align: center; gap: {10 * unit:.0f}px;\n"
        f"        padding: {22 * unit:.0f}px {32 * unit:.0f}px; border-radius: {22 * unit:.0f}px;\n"
        "        background: rgba(12, 14, 18, 0.80); color: #fff;\n"
        f"        font-family: {font_stack(None)};\n"
        f"        box-shadow: 0 {6 * unit:.0f}px {24 * unit:.0f}px rgba(0, 0, 0, 0.40); }}\n"
        f"      .hook-{index} .hook-headline {{ font-size: {72 * unit:.0f}px; font-weight: 800;\n"
        "        line-height: 1.15; color: #fff; }\n"
        f"      .hook-{index} .hook-sub {{ font-size: {40 * unit:.0f}px; font-weight: 700;\n"
        f"        line-height: 1.2; color: {ACCENT}; }}\n"
        f"{keyframes}"
    )
    return markup, css
