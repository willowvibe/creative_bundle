"""Pure helpers for the isometric SVG look used by the chart layouts.

World units are plain numbers with ``z`` up. :func:`project` maps a world point
to SVG user units; :func:`box_faces` turns a box into its three visible faces,
always as four-point paths in the same command order so two heights can be
interpolated by the CSS ``d: path(...)`` animation. Nothing here touches the
compiler, the clock or the design tokens: the functions are pure strings and
numbers, deterministic for the same input.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import NamedTuple

__all__ = [
    "COS30",
    "BoxFaces",
    "Bounds",
    "IsoTone",
    "board",
    "bounds",
    "box_faces",
    "depth_key",
    "grow_css",
    "mix_hex",
    "project",
    "solid_tone",
    "tone",
]

#: The isometric axes drop 30 degrees from the horizontal.
COS30 = math.cos(math.radians(30.0))

#: Faces are always emitted in this order: the +y face, the +x face, then top.
FACE_NAMES = ("left", "right", "top")

Point = tuple[float, float]


class BoxFaces(NamedTuple):
    """The three visible paths of a box, all in ``M ... L ... L ... L ... Z``."""

    left: str
    right: str
    top: str


class IsoTone(NamedTuple):
    """Face and stroke colours for one base colour."""

    top: str
    left: str
    right: str
    stroke: str


@dataclass(frozen=True)
class Bounds:
    """A projected point cloud's extent, its SVG ``viewBox`` and aspect ratio."""

    min_x: float
    min_y: float
    max_x: float
    max_y: float
    margin: float = 0.0

    @property
    def width(self) -> float:
        return (self.max_x - self.min_x) + 2.0 * self.margin

    @property
    def height(self) -> float:
        return (self.max_y - self.min_y) + 2.0 * self.margin

    @property
    def view_box(self) -> str:
        """``"min-x min-y width height"`` for an SVG ``viewBox`` attribute."""
        left = self.min_x - self.margin
        top = self.min_y - self.margin
        return f"{_fmt(left)} {_fmt(top)} {_fmt(self.width)} {_fmt(self.height)}"

    @property
    def aspect(self) -> float:
        """Width over height; a degenerate (zero-height) box reads as square."""
        if self.height <= 0.0:
            return 1.0
        return self.width / self.height


def project(x: float, y: float, z: float) -> Point:
    """Project a world point with ``z`` up into isometric SVG user units."""
    x, y, z = float(x), float(y), float(z)
    return ((x - y) * COS30, (x + y) * 0.5 - z)


def _fmt(value: float) -> str:
    """Three decimals, never ``-0.000``."""
    rounded = round(float(value), 3) + 0.0
    return f"{rounded:.3f}"


def _face(points: Sequence[Sequence[float]]) -> str:
    """A four-point face path; the structure never depends on its height."""
    if len(points) != 4:
        raise ValueError(f"a face needs exactly four points, got {len(points)}")
    projected = [project(*point) for point in points]
    pairs = [f"{_fmt(sx)},{_fmt(sy)}" for sx, sy in projected]
    return f"M {pairs[0]} L {pairs[1]} L {pairs[2]} L {pairs[3]} Z"


def box_faces(x: float, y: float, w: float, d: float, z0: float, h: float) -> BoxFaces:
    """The left (+y), right (+x) and top faces of a box as projected paths.

    The footprint is ``(x, y, w, d)`` and the box spans ``z0`` to ``z0 + h``.
    Every path keeps exactly four points at every height, so any two boxes with
    the same footprint interpolate under a CSS keyframe on ``d``.
    """
    x, y, w, d, z0, h = (float(value) for value in (x, y, w, d, z0, h))
    z1 = z0 + h
    left = _face(
        [
            (x, y + d, z0),
            (x + w, y + d, z0),
            (x + w, y + d, z1),
            (x, y + d, z1),
        ]
    )
    right = _face(
        [
            (x + w, y, z0),
            (x + w, y + d, z0),
            (x + w, y + d, z1),
            (x + w, y, z1),
        ]
    )
    top = _face(
        [
            (x, y, z1),
            (x + w, y, z1),
            (x + w, y + d, z1),
            (x, y + d, z1),
        ]
    )
    return BoxFaces(left=left, right=right, top=top)


def _rgb(color: str) -> tuple[int, int, int]:
    text = str(color).strip()
    if text.startswith("#"):
        text = text[1:]
    if len(text) == 3:
        text = "".join(ch * 2 for ch in text)
    if re.fullmatch(r"[0-9a-fA-F]{6}", text) is None:
        raise ValueError(f"not a hex colour: {color!r}")
    return int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16)


def _hex(rgb: Sequence[int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(int(channel) for channel in rgb))


def _mix(
    source: tuple[int, int, int], target: tuple[int, int, int], amount: float
) -> tuple[int, int, int]:
    return (
        round(source[0] + (target[0] - source[0]) * amount),
        round(source[1] + (target[1] - source[1]) * amount),
        round(source[2] + (target[2] - source[2]) * amount),
    )


def tone(base_hex: str, paper_hex: str) -> IsoTone:
    """Face tints and stroke for ``base_hex`` on a ``paper_hex`` surface.

    The top is the lightest face, the left face slightly darker and the right
    face darkest; the stroke is the base darkened toward black.
    """
    base = _rgb(base_hex)
    paper = _rgb(paper_hex)
    return IsoTone(
        top=_hex(_mix(base, paper, 0.74)),
        left=_hex(_mix(base, paper, 0.50)),
        right=_hex(_mix(base, paper, 0.28)),
        stroke=_hex(_mix(base, (0, 0, 0), 0.30)),
    )


def mix_hex(source_hex: str, target_hex: str, amount: float) -> str:
    """``source_hex`` moved ``amount`` (0-1) of the way toward ``target_hex``."""
    return _hex(_mix(_rgb(source_hex), _rgb(target_hex), max(0.0, min(1.0, float(amount)))))


def solid_tone(base_hex: str) -> IsoTone:
    """Opaque shading for a dark or saturated box: top lightest, right darkest.

    Unlike :func:`tone` this keeps the base colour recognisable (the left face
    is the base itself), for filled tiles that must stay dark on a pale board.
    """
    base = _rgb(base_hex)
    return IsoTone(
        top=_hex(_mix(base, (255, 255, 255), 0.22)),
        left=_hex(base),
        right=_hex(_mix(base, (0, 0, 0), 0.22)),
        stroke=_hex(_mix(base, (0, 0, 0), 0.45)),
    )


def _slab(
    faces: BoxFaces,
    shade: IsoTone,
    *,
    stroke_width: str,
    slab: str,
) -> str:
    parts = [f'<g class="iso-board-slab iso-board-{slab}">']
    for name, path in zip(FACE_NAMES, faces, strict=True):
        fill = getattr(shade, name)
        parts.append(
            f'<path class="iso-board-face iso-face-{name}" d="{path}" '
            f'fill="{fill}" stroke="{shade.stroke}" stroke-width="{stroke_width}" '
            'stroke-linejoin="round" />'
        )
    parts.append("</g>")
    return "".join(parts)


def board(
    x: float,
    y: float,
    w: float,
    d: float,
    *,
    base_hex: str = "#D8CBB6",
    paper_hex: str = "#FFFFFF",
) -> str:
    """Markup for the two stacked thin slabs that a chart stands on.

    The lower slab is slightly wider than the upper one, so the pair reads as a
    double outline. The returned ``<g>`` fragment expects to live inside an SVG
    whose ``viewBox`` already includes the board and everything above it.
    """
    x, y, w, d = (float(value) for value in (x, y, w, d))
    shade = tone(base_hex, paper_hex)
    thickness = max(0.04, 0.06 * min(abs(w), abs(d)))
    lower = thickness * 0.72
    rim = max(0.02, thickness * 0.45)
    stroke_width = _fmt(max(0.02, 0.006 * min(abs(w), abs(d))))
    bottom = box_faces(x - rim, y - rim, w + 2 * rim, d + 2 * rim, -(thickness + lower), lower)
    top = box_faces(x, y, w, d, -thickness, thickness)
    return _slab(bottom, shade, stroke_width=stroke_width, slab="bottom") + _slab(
        top, shade, stroke_width=stroke_width, slab="top"
    )


def bounds(points: Iterable[Sequence[float]], margin: float = 2.0) -> Bounds:
    """Bounding box of projected or world points, with a margin in user units.

    A point with three components is projected first; a two-component point is
    already in SVG user units. Empty input gives a zero-size box at the origin.
    """
    projected: list[Point] = []
    for raw in points:
        values = tuple(float(value) for value in raw)
        if len(values) == 3:
            projected.append(project(values[0], values[1], values[2]))
        elif len(values) == 2:
            projected.append((values[0], values[1]))
        else:
            raise ValueError(f"a point needs two or three components, got {len(values)}")
    margin = max(0.0, float(margin))
    if not projected:
        return Bounds(0.0, 0.0, 0.0, 0.0, margin)
    xs = [point[0] for point in projected]
    ys = [point[1] for point in projected]
    return Bounds(min(xs), min(ys), max(xs), max(ys), margin)


def _css_ident(name: str) -> str:
    ident = re.sub(r"[^A-Za-z0-9_-]", "_", str(name).strip())
    if not ident:
        raise ValueError("a grow animation needs a non-empty name")
    return f"_{ident}" if ident[0].isdigit() else ident


def _three_faces(faces: BoxFaces | Sequence[str]) -> tuple[str, str, str]:
    if isinstance(faces, BoxFaces):
        return faces.left, faces.right, faces.top
    values = tuple(faces)
    if len(values) != 3:
        raise ValueError(f"expected three face paths, got {len(values)}")
    return values[0], values[1], values[2]


def grow_css(
    name: str,
    lo_faces: BoxFaces | Sequence[str],
    hi_faces: BoxFaces | Sequence[str],
    duration: float,
    delay_expr: str,
) -> str:
    """Keyframes and rules that grow one box from its low to its high faces.

    Each face animates its own ``d`` path; all three share the duration, easing
    and ``animation-fill-mode: both``, and read their start from ``delay_expr``
    (usually ``var(--d, 0s)`` so one resolved cue drives the whole chart).
    """
    ident = _css_ident(name)
    seconds = float(duration)
    if not math.isfinite(seconds) or seconds < 0.0:
        raise ValueError(f"animation duration must be finite and non-negative, got {duration!r}")
    low = _three_faces(lo_faces)
    high = _three_faces(hi_faces)
    lines: list[str] = []
    for face_name, start, end in zip(FACE_NAMES, low, high, strict=True):
        keyframes = f"iso_{ident}_{face_name}"
        lines.extend(
            [
                f"@keyframes {keyframes} {{",
                f'  from {{ d: path("{start}"); }}',
                f'  to {{ d: path("{end}"); }}',
                "}",
                f".{ident} .iso-face-{face_name} {{",
                f"  animation-name: {keyframes};",
                f"  animation-duration: {seconds:.3f}s;",
                "  animation-timing-function: ease-out;",
                "  animation-fill-mode: both;",
                f"  animation-delay: {delay_expr};",
                "}",
            ]
        )
    return "\n".join(lines) + "\n"


def depth_key(x: float, y: float, w: float = 0.0, d: float = 0.0) -> float:
    """Sort key for back-to-front drawing: smaller ``x + y`` draws first.

    Pass a box's footprint to key by its front corner (``x + w + y + d``); pass
    only ``x`` and ``y`` to key a single point or column.
    """
    return float(x) + float(y) + float(w) + float(d)
