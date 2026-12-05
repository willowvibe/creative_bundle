"""Raw-footage edits (cooking, vlogs) from a YAML edit list: ``ve footage-edit edit.yaml``.

Ported from the 2026-12-04 laddu video's one-off ``build.py``; see ``docs/RENDERING.md``.
"""

from video_editor_pipelines.footage_edit.edl import Edit, Shot, load_edit

__all__ = ["Edit", "Shot", "load_edit"]
