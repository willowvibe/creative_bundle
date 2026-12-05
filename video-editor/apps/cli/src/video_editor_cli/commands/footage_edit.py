"""`ve footage-edit`: render a raw-footage video (cooking, vlog) from a YAML edit list.

The edit list names the clips (in/out, speed, zoom, focus, transition, label, voice anchors); the
narration file supplies the captions. See docs/RENDERING.md ("Raw-footage edits").
"""

from __future__ import annotations

from pathlib import Path

import typer


def register_footage_edit(app: typer.Typer) -> None:
    """Register the ``footage-edit`` command."""

    @app.command(name="footage-edit")
    def footage_edit(
        edit_yaml: Path = typer.Argument(
            ..., exists=True, dir_okay=False, help="Edit list YAML (shots, voice, overlays)."
        ),
        only: list[str] = typer.Option(
            [],
            "--only",
            help=(
                "Run only these stages (repeatable): plan, gfx, segments, video, audio, captions,"
                " mux; extras: voice (paid ElevenLabs, missing scene files only), pauses."
            ),
        ),
        preview: bool = typer.Option(False, "--preview", help="Half-size render (e.g. 960x540)."),
    ) -> None:
        """Render a raw-footage edit: GPU segments, piece assembly, mix, captions, watermark."""
        from video_editor_pipelines.footage_edit.edl import load_edit
        from video_editor_pipelines.footage_edit.render import EXTRA_STAGES, STAGES, run_edit

        for s in only:
            if s not in STAGES + EXTRA_STAGES:
                raise typer.BadParameter(f"unknown stage {s!r}", param_hint="--only")
        edit = load_edit(edit_yaml)
        final = run_edit(edit, list(only) or None, preview=preview, log=typer.echo)
        if final is not None:
            typer.echo(f"done: {final}")
