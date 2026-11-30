"""Free pre-voice check: load a `ve explain` script and test-render every chart scene.

usage (from video-editor): uv run python ../video-projects/.claude/skills/deveekitchen-video/chart_check.py <script.md>
Exits 1 if the script fails to load or any typographic scene fails to render.
"""
import sys

from video_editor_core.designs import load_design
from video_editor_core.typographic_scenes import render_typographic
from video_editor_pipelines.explainer_script import load_explainer_script

script = load_explainer_script(sys.argv[1])
design = load_design("cream_editorial")
failed = 0
for i, sc in enumerate(script.scenes):
    if sc.visual != "typographic":
        continue
    try:
        render_typographic({"id": sc.id, "props": {**sc.props, "layout": sc.layout}, "narration": sc.narration},
                           design, index=i, duration=15.0, width=1920)
        print("ok ", i + 1, sc.layout)
    except Exception as exc:  # report every scene, then fail
        failed += 1
        print("ERR", i + 1, sc.layout, "->", exc)
sys.exit(1 if failed else 0)
