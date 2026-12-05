"""Frame-exact timeline math for a raw-footage edit (no FFmpeg here, so it is cheap to test).

Every shot has a whole number of frames and every transition a whole number of frames; a transition into
shot ``i`` overlaps the tail of shot ``i-1`` and the head of shot ``i``. The output is assembled from
*body* pieces (a shot minus its overlaps) and *transition* pieces (xfade of tail and head), so the total is
``sum(shot frames) - sum(transition frames)``.
"""

from __future__ import annotations

from dataclasses import dataclass

from video_editor_pipelines.footage_edit.edl import Edit


@dataclass(frozen=True)
class Overlay:
    png: str
    t0: float
    t1: float
    pop: float | None = None  # pop SFX gain (dB) at t0, or None


@dataclass(frozen=True, order=True)
class VoiceEvent:
    t: float  # timeline seconds
    scene: int
    start: float  # seconds into the scene's voice file
    end: float


@dataclass(frozen=True)
class Piece:
    """One assembly piece. ``kind`` is ``body`` (frames ``a``..``b`` of shot ``shot``) or ``trans``
    (the last ``frames`` of shot ``shot - 1`` xfaded with the first ``frames`` of shot ``shot``)."""

    kind: str
    shot: int
    a: int
    b: int
    frames: int
    start: int  # first output frame of the piece
    xfade: str = ""


def shot_frames(edit: Edit) -> list[int]:
    return [s.frames(edit.fps) for s in edit.shots]


def trans_frames(edit: Edit, i: int) -> int:
    """Frames of the transition into shot ``i`` (0 for the first shot and past the end)."""
    if 0 < i < len(edit.shots):
        return edit.transitions[edit.shots[i].trans][1]
    return 0


def start_frames(edit: Edit) -> list[int]:
    """First output frame of each shot."""
    starts, f = [], 0
    for i, n in enumerate(shot_frames(edit)):
        f -= trans_frames(edit, i)
        starts.append(f)
        f += n
    return starts


def starts(edit: Edit) -> list[float]:
    """Start time (s) of each shot on the output timeline."""
    return [f / edit.fps for f in start_frames(edit)]


def total_frames(edit: Edit) -> int:
    n = len(edit.shots)
    return sum(shot_frames(edit)) - sum(trans_frames(edit, i) for i in range(n))


def total(edit: Edit) -> float:
    return total_frames(edit) / edit.fps


def shot_dur(edit: Edit, i: int) -> float:
    return edit.shots[i].frames(edit.fps) / edit.fps


def voice_events(edit: Edit) -> tuple[list[VoiceEvent], list[str]]:
    """Voice chunks on the timeline (sorted) plus warnings where one runs into the next."""
    st = starts(edit)
    ev = sorted(
        VoiceEvent(st[i] + v.at, v.scene, v.start, v.end)
        for i, s in enumerate(edit.shots)
        for v in s.vo
    )
    warns = []
    for e, nxt in zip(ev, ev[1:], strict=False):
        if e.t + (e.end - e.start) > nxt.t - edit.audio.voice_gap:
            warns.append(
                f"voice overlap: scene {e.scene} chunk ends {e.t + e.end - e.start:.2f}"
                f" > next {nxt.t:.2f}"
            )
    return ev, warns


def label_png(name: str) -> str:
    return f"label_{name.lower().replace(' ', '_')}.png"


def overlays(edit: Edit) -> list[Overlay]:
    """Every overlay on the output timeline, in a stable order."""
    st = starts(edit)
    n = len(edit.shots)
    ov: list[Overlay] = []
    for i, s in enumerate(edit.shots):
        end = st[i] + shot_dur(edit, i)
        if s.title:
            last = min(i + s.title, n) - 1
            ov.append(
                Overlay("title.png", st[i] + 0.3, st[last] + shot_dur(edit, last) - 0.4, -11.0)
            )
        if s.label:
            ov.append(Overlay(label_png(s.label), st[i] + s.label_at, end - 0.2, -11.0))
        if s.step:
            ov.append(Overlay(f"step_{s.step}.png", st[i] + 0.4, st[i] + 4.4, -11.0))
        for o in s.overlays:
            last = min(i + o.span, n) - 1
            to = st[last] + shot_dur(edit, last) + o.to if o.to < 0 else st[i] + o.to
            ov.append(Overlay(o.png, st[i] + o.at, to, o.pop))
    ev, _ = voice_events(edit)

    def voice_t(scene: int) -> float:
        for e in ev:
            if e.scene == scene:
                return e.t
        raise ValueError(f"overlay anchored to voice scene {scene}, which has no chunk")

    lo = edit.list_overlay
    if lo is not None:
        v = voice_t(lo.voice)
        ov.append(Overlay("list_panel.png", v - lo.lead, v + lo.until, None))
        for k, at in enumerate(lo.times):
            ov.append(Overlay(f"list_{k:02d}.png", v + at, v + lo.until, lo.pop))
    for to_ in edit.overlays:
        base = voice_t(to_.voice) if to_.voice is not None else 0.0
        ov.append(Overlay(to_.png, base + to_.at, base + to_.to, to_.pop))
    return ov


def shot_overlays(edit: Edit, i: int) -> list[tuple[str, float, float]]:
    """Overlays touching shot ``i``, in the shot's local time."""
    st = starts(edit)
    s0, s1 = st[i], st[i] + shot_dur(edit, i)
    return [(o.png, o.t0 - s0, o.t1 - s0) for o in overlays(edit) if o.t1 > s0 and o.t0 < s1]


def plan_pieces(edit: Edit) -> list[Piece]:
    """Body and transition pieces in output order; their frames add up to :func:`total_frames`."""
    fr = shot_frames(edit)
    sf = start_frames(edit)
    pieces: list[Piece] = []
    for i in range(len(edit.shots)):
        if i:
            d = trans_frames(edit, i)
            kind = edit.transitions[edit.shots[i].trans][0]
            pieces.append(Piece("trans", i, fr[i - 1] - d, fr[i - 1], d, sf[i], kind))
        b0, b1 = trans_frames(edit, i), fr[i] - trans_frames(edit, i + 1)
        if b1 <= b0:
            raise ValueError(
                f"shot {i} is {fr[i]} frames, too short for its transitions "
                f"({trans_frames(edit, i)} in + {trans_frames(edit, i + 1)} out)"
            )
        pieces.append(Piece("body", i, b0, b1, b1 - b0, sf[i] + b0))
    return pieces


def sfx_events(edit: Edit) -> list[tuple[str, float, float]]:
    """(sfx file, time, gain dB): a pop on each overlay that asks for one, a swoosh before whips/flashes."""
    out = [("pop.wav", o.t0, o.pop) for o in overlays(edit) if o.pop is not None]
    st = starts(edit)
    for i, s in enumerate(edit.shots):
        if i and s.trans in ("whip", "flash"):
            out.append(("swoosh.wav", st[i] - 0.15, edit.audio.swoosh_db))
    return out


def endcard_start(edit: Edit) -> float | None:
    """Timeline start of the first end-card shot, if any."""
    st = starts(edit)
    for i, s in enumerate(edit.shots):
        if s.endcard:
            return st[i]
    return None
