"""The edit list for a raw-footage video (cooking, vlog): a YAML file loaded into typed models.

One YAML file describes the whole edit: where the footage and voice live, the grade, and one entry per
shot (clip, in/out, speed, zoom, focus, transition, label, voice anchors). See ``docs/RENDERING.md``
("Raw-footage edits") for the full schema and ``examples/footage_edit/edit.example.yaml`` for a sample.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from video_editor_core.constants import REPO_ROOT

Zoom = Literal["", "push", "pull", "punch"]

#: transition INTO a shot: name -> (xfade kind, length in frames). Whole frames keep the timeline exact.
DEFAULT_TRANSITIONS: dict[str, tuple[str, int]] = {
    "cut": ("fade", 1),
    "dis": ("fade", 9),
    "whip": ("slideleft", 10),
    "flash": ("fadewhite", 9),
    "fade": ("fadeblack", 21),
}

_SFX_DIR = REPO_ROOT / "packages/core/src/video_editor_core/assets/sfx"


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class VoiceAnchor(_Model):
    """Play ``[start, end]`` seconds of scene ``scene``'s voice file, ``at`` seconds into the shot.

    YAML accepts the long form ``{scene: 3, start: 4.49, end: 10.36, at: 0.3}`` or the short list
    ``[3, 4.49, 10.36, 0.3]``.
    """

    scene: int
    start: float
    end: float
    at: float = 0.0

    @model_validator(mode="before")
    @classmethod
    def _from_list(cls, v: Any) -> Any:
        if isinstance(v, list | tuple):
            if len(v) != 4:
                raise ValueError("voice anchor list must be [scene, start, end, at]")
            return {"scene": v[0], "start": v[1], "end": v[2], "at": v[3]}
        return v

    @model_validator(mode="after")
    def _ordered(self) -> VoiceAnchor:
        if self.end <= self.start:
            raise ValueError(f"voice anchor end {self.end} must be after start {self.start}")
        return self


class KitchenSound(_Model):
    """Use another clip's own sound (from ``at`` seconds) under this shot, e.g. when the raw has speech."""

    clip: int
    at: float = 0.0


class ShotOverlay(_Model):
    """A PNG over this shot. ``at``/``to`` are seconds from the shot start; ``to`` < 0 counts back from
    the end of the shot ``span - 1`` shots later (``span: 2`` runs it over the next shot too)."""

    png: str
    at: float = 0.0
    to: float = -0.2
    span: int = 1
    pop: float | None = -11.0


class Shot(_Model):
    """One entry of the edit list: a stretch of a clip, a photo, or the end card."""

    clip: int | None = None
    photo: str | None = None
    endcard: bool = False
    in_: float = Field(0.0, alias="in")
    out: float | None = None
    dur: float | None = None
    speed: float = 1.0
    zoom: Zoom = ""
    focus: tuple[float, float] = (0.5, 0.5)
    trans: str = "dis"
    label: str = ""
    label_at: float = 0.5
    step: int = 0
    ycrop: float = 0.5
    title: int = 0
    vo: list[VoiceAnchor] = Field(default_factory=list)
    kitchen: KitchenSound | None = None
    overlays: list[ShotOverlay] = Field(default_factory=list)

    @field_validator("zoom", mode="before")
    @classmethod
    def _none_zoom(cls, v: Any) -> Any:
        return "" if v in (None, "none") else v

    @model_validator(mode="after")
    def _one_source(self) -> Shot:
        kinds = sum([self.clip is not None, self.photo is not None, self.endcard])
        if kinds != 1:
            raise ValueError("a shot needs exactly one of clip, photo or endcard")
        if self.clip is not None:
            if self.out is None:
                raise ValueError(f"clip {self.clip}: 'out' is required")
            if self.out <= self.in_:
                raise ValueError(f"clip {self.clip}: out {self.out} must be after in {self.in_}")
            if self.speed <= 0:
                raise ValueError("speed must be > 0")
        elif self.dur is None or self.dur <= 0:
            raise ValueError("photo and endcard shots need a positive 'dur'")
        return self

    @property
    def is_clip(self) -> bool:
        return self.clip is not None

    def frames(self, fps: int) -> int:
        """Output frames of this shot (at least 2)."""
        if self.is_clip:
            assert self.out is not None
            raw = (self.out - self.in_) / self.speed
        else:
            assert self.dur is not None
            raw = self.dur
        return max(round(raw * fps), 2)


class Grade(_Model):
    """Light colour grade: libplacebo contrast/saturation/gamma plus an FFmpeg colorbalance."""

    contrast: float = 1.06
    saturation: float = 1.12
    gamma: float = 0.98
    colorbalance: str = "rs=0.03:gs=0.0:bs=-0.04:rm=0.02:bm=-0.02"

    @property
    def eq(self) -> str:
        """The same grade as FFmpeg CPU filters (for stills, graded once)."""
        return (
            f"eq=contrast={self.contrast}:saturation={self.saturation}:gamma={self.gamma},"
            f"colorbalance={self.colorbalance}"
        )


class Style(_Model):
    """Colours and fonts for generated graphics (labels, step pills, title, end card, watermark)."""

    accent: str = "#FFD34D"
    pill: str = "#F3DDA8"
    step: str = "#A8452F"
    red: str = "#E0283F"
    ink: str = "#2B1A10"
    latin_font: str = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
    script_font: str = "/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf"
    script_range: tuple[str, str] = ("ఀ", "౿")


class TitleCard(_Model):
    headline: str
    sub: str = ""


class EndCard(_Model):
    photo: str
    lines: list[str] = Field(default_factory=list)
    brand: str = ""
    text_png: str = "endcard_text.png"
    blur: int = 40
    brightness: float = -0.22
    saturation: float = 0.8


class ListOverlay(_Model):
    """An ingredient/item list on a soft left panel, chips popping in at times after a voice chunk."""

    items: list[str]
    times: list[float]
    voice: int
    until: float
    lead: float = 0.3
    highlight: list[str] = Field(default_factory=list)
    pop: float = -22.0

    @model_validator(mode="after")
    def _same_len(self) -> ListOverlay:
        if len(self.items) != len(self.times):
            raise ValueError("list overlay: items and times must have the same length")
        return self


class TimelineOverlay(_Model):
    """A PNG placed on the output timeline: absolute seconds, or relative to a scene's first voice chunk."""

    png: str
    at: float
    to: float
    voice: int | None = None
    pop: float | None = None


class Watermark(_Model):
    """Channel watermark, burned in until just after the end card starts.

    ``png`` uses a ready image (full-frame RGBA); otherwise ``text`` is drawn at the crop-proof place
    (owner rule 2026-12-04): right side, set in from the edge, around ``y`` of the frame height.
    """

    text: str = ""
    png: str | None = None
    y: float = 0.70
    inset: float = 0.07
    opacity: float = 0.38
    after_endcard: float = 0.35


class VoiceTTS(_Model):
    """ElevenLabs settings for ``--only voice`` (paid; generates only missing scene files)."""

    voice_id: str
    model: str = "eleven_v4"
    stability: float = 0.5
    similarity_boost: float = 0.8
    style: float = 0.2
    speed: float = 1.0


class AudioMix(_Model):
    lufs: float = -14.0
    music_db: float = -19.0
    kitchen_db: float = -20.0
    endcard_music_gain: float = 2.3
    atempo_max: float = 1.5
    voice_gap: float = 0.15
    swoosh_db: float = -12.0


class Encoder(_Model):
    cq: int = 17
    preset: str = "p5"
    workers: int = 4
    piece_workers: int = 6


class Edit(_Model):
    """A whole raw-footage edit. Relative paths resolve against the YAML file's folder."""

    title: str = ""
    slug: str
    fps: int = 30
    width: int = 1920
    height: int = 1080
    footage: str
    clips: str = "*.mp4"
    portrait: list[int] = Field(default_factory=list)
    voice_dir: str = "audio"
    voice_file: str = "s{scene:02d}.mp3"
    narration: str = "narration.md"
    language: str = "te"
    tts: VoiceTTS | None = None
    gfx_dir: str = "gfx"
    out_dir: str = "out"
    music: str | None = None
    grade: Grade = Field(default_factory=Grade)
    style: Style = Field(default_factory=Style)
    transitions: dict[str, tuple[str, int]] = Field(
        default_factory=lambda: dict(DEFAULT_TRANSITIONS)
    )
    steps: dict[int, str] = Field(default_factory=dict)
    title_card: TitleCard | None = None
    endcard: EndCard | None = None
    list_overlay: ListOverlay | None = None
    overlays: list[TimelineOverlay] = Field(default_factory=list)
    watermark: Watermark | None = None
    audio: AudioMix = Field(default_factory=AudioMix)
    encoder: Encoder = Field(default_factory=Encoder)
    shots: list[Shot]

    #: folder of the YAML file; set by :func:`load_edit`
    base: Path = Field(default=Path("."), exclude=True)

    @model_validator(mode="after")
    def _check(self) -> Edit:
        if not self.shots:
            raise ValueError("the edit list has no shots")
        for i, s in enumerate(self.shots):
            if s.trans not in self.transitions:
                raise ValueError(f"shot {i}: unknown transition {s.trans!r}")
            if s.endcard and self.endcard is None:
                raise ValueError(f"shot {i} is an end card but the edit has no 'endcard' section")
            if s.step and s.step not in self.steps:
                raise ValueError(f"shot {i}: step {s.step} has no text in 'steps'")
        return self

    # ------------------------------------------------------------ paths
    def path(self, p: str | Path) -> Path:
        q = Path(p).expanduser()
        return q if q.is_absolute() else (self.base / q).resolve()

    @property
    def out(self) -> Path:
        return self.path(self.out_dir)

    @property
    def gfx(self) -> Path:
        return self.path(self.gfx_dir)

    @property
    def footage_dir(self) -> Path:
        return self.path(self.footage)

    def clip_paths(self) -> list[Path]:
        return sorted(self.footage_dir.glob(self.clips))

    def clip_path(self, n: int) -> Path:
        """Clip ``n`` (1-based) in sorted (recording) order."""
        paths = self.clip_paths()
        if not 1 <= n <= len(paths):
            raise ValueError(f"clip {n} not found: {len(paths)} clips match {self.clips!r}")
        return paths[n - 1]

    def photo_path(self, name: str) -> Path:
        """A photo by file name, or by a glob / stamp fragment inside the footage folder."""
        p = self.path(name)
        if p.exists():
            return p
        hits = sorted(self.footage_dir.glob(name if any(c in name for c in "*?[") else f"*{name}*"))
        hits = [h for h in hits if h.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".heic")]
        if not hits:
            raise ValueError(f"photo {name!r} not found in {self.footage_dir}")
        return hits[0]

    def voice_path(self, scene: int) -> Path:
        return self.path(self.voice_dir) / self.voice_file.format(scene=scene)

    def music_path(self) -> Path:
        return self.path(self.music) if self.music else REPO_ROOT / "assets/music/default.mp3"

    @staticmethod
    def sfx_path(name: str) -> Path:
        return _SFX_DIR / name


def load_edit(path: Path) -> Edit:
    """Load and validate an edit list YAML."""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a mapping at the top level")
    edit = Edit.model_validate(data)
    edit.base = Path(path).resolve().parent
    return edit
