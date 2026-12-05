"""Captions for a raw-footage edit: whole narration sentences mapped onto the voice chunks.

The narration file has ``## Scene N`` blocks with a ``narration: |`` paragraph (the same file the voice
was generated from). Voice chunks are cut at pauses, so each holds whole sentences: a sentence goes to the
chunk its character midpoint falls in, then a chunk's sentences share its time by character length.
"""

from __future__ import annotations

import re
from pathlib import Path

from video_editor_pipelines.footage_edit.timeline import VoiceEvent

Cue = tuple[float, float, str]

_SCENE = re.compile(r"^## Scene (\d+).*$", re.M)
_NARRATION = re.compile(r"^narration: \|\n((?:  .*\n?)+)", re.M)


def narration_scenes(md: str) -> dict[int, str]:
    """Scene number -> narration text (lines joined with spaces)."""
    parts = _SCENE.split(md)
    out: dict[int, str] = {}
    for num, block in zip(parts[1::2], parts[2::2], strict=True):
        m = _NARRATION.search(block)
        if m:
            out[int(num)] = " ".join(m.group(1).split())
    return out


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.?!।])\s+", " ".join(text.split())) if s.strip()]


def map_sentences(sents: list[str], chunks: list[tuple[float, float, float]]) -> list[Cue]:
    """Spread ``sents`` over ``chunks`` (timeline start, file start, file end) -> cues."""
    if not sents or not chunks:
        return []
    chars = sum(len(x) for x in sents)
    dur = sum(b - a for _, a, b in chunks)
    bounds, acc = [], 0.0
    for _, a, b in chunks:
        acc += (b - a) / dur
        bounds.append(acc)
    groups: list[list[str]] = [[] for _ in chunks]
    pos = 0.0
    for x in sents:
        mid = (pos + len(x) / 2) / chars
        pos += len(x)
        k = next((k for k, edge in enumerate(bounds) if mid <= edge + 1e-9), len(bounds) - 1)
        groups[k].append(x)
    cues: list[Cue] = []
    for (t, a, b), g in zip(chunks, groups, strict=True):
        if not g:
            continue
        gc = sum(len(x) for x in g)
        cur = t
        for x in g:
            d = (b - a) * len(x) / gc
            cues.append((cur, cur + d - 0.05, x))
            cur += d
    return cues


def build_cues(narration_md: str, events: list[VoiceEvent]) -> list[Cue]:
    scenes = narration_scenes(narration_md)
    by_scene: dict[int, list[tuple[float, float, float]]] = {}
    for e in events:
        by_scene.setdefault(e.scene, []).append((e.t, e.start, e.end))
    cues: list[Cue] = []
    for sc, chunks in by_scene.items():
        if sc not in scenes:
            raise ValueError(f"voice scene {sc} has no '## Scene {sc}' narration block")
        cues += map_sentences(split_sentences(scenes[sc]), chunks)
    return sorted(cues)


def srt_time(t: float) -> str:
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def to_srt(cues: list[Cue]) -> str:
    return "\n".join(
        f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{x}\n" for i, (a, b, x) in enumerate(cues, 1)
    )


def write_srt(narration: Path, events: list[VoiceEvent], out: Path) -> int:
    cues = build_cues(narration.read_text(encoding="utf-8"), events)
    out.write_text(to_srt(cues), encoding="utf-8")
    return len(cues)
