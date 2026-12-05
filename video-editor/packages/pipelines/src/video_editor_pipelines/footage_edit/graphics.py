"""Overlay PNGs for a raw-footage edit (PIL + raqm shaping), full-frame RGBA at the edit's size.

Ported from the laddu video's ``graphics.py``. Generates only the files the edit needs and only when the
project's own ``gfx_dir`` does not already hold one with that name, so a hand-made PNG always wins.
Mixed-script text is drawn in runs: Noto Sans Telugu (the ``script_font``) has no Latin glyphs.
Layout numbers are for 1920x1080 and scale with the frame width.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from video_editor_pipelines.footage_edit.edl import Edit, Style
from video_editor_pipelines.footage_edit.timeline import label_png, overlays

Font = ImageFont.FreeTypeFont


class Painter:
    """Text and pill drawing in one style at one frame size."""

    def __init__(self, style: Style, w: int, h: int) -> None:
        self.style, self.w, self.h = style, w, h
        self.k = w / 1920

    def font(self, path: str, size: int) -> Font:
        return ImageFont.truetype(path, round(size * self.k), layout_engine=ImageFont.Layout.RAQM)

    def latin(self, size: int) -> Font:
        return self.font(self.style.latin_font, size)

    def script(self, size: int) -> Font:
        return self.font(self.style.script_font, size)

    def runs(self, text: str, size: int) -> list[tuple[str, Font]]:
        """Split text into runs: script letters in the script font, the rest in the Latin font."""
        lo, hi = self.style.script_range
        out: list[list[str]] = []
        for ch in text:
            kind = "t" if lo <= ch <= hi else ("s" if ch == " " else "l")
            if out and (kind == "s" or out[-1][1] == kind):
                out[-1][0] += ch
            else:
                out.append([ch, kind])
        return [(t, self.script(size) if k == "t" else self.latin(size)) for t, k in out]

    def mixed_width(self, text: str, size: int) -> float:
        return sum(f.getlength(t) for t, f in self.runs(text, size))

    def draw_mixed(
        self, d: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, size: int, fill: str
    ) -> None:
        x, y = xy
        ref = self.latin(size)
        for t, f in self.runs(text, size):
            dy = (
                ref.getmetrics()[0] - f.getmetrics()[0]
            )  # align baselines (script font ascends higher)
            d.text((x, y + dy), t, font=f, fill=fill)
            x += f.getlength(t)

    @staticmethod
    def shadowed(canvas: Image.Image, box_draw: Callable[[ImageDraw.ImageDraw], None]) -> None:
        """Draw via ``box_draw`` on a layer, add a soft drop shadow under it, composite onto canvas."""
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        box_draw(ImageDraw.Draw(layer))
        alpha = layer.split()[3]
        shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        shadow.putalpha(alpha.point(lambda a: int(a * 0.45)))
        shadow = shadow.filter(ImageFilter.GaussianBlur(10))
        canvas.alpha_composite(shadow, (0, 6))
        canvas.alpha_composite(layer)

    def pill(
        self,
        text: str,
        fnt: Font,
        fill: str,
        ink: str,
        pad: tuple[int, int] = (30, 14),
        dot: str | None = None,
        mixed: int = 0,
    ) -> Image.Image:
        x0, t, r, b = fnt.getbbox("Ag" if mixed else text)
        tw, th = (self.mixed_width(text, mixed) if mixed else r - x0), b - t
        dot_w = 34 if dot else 0
        w, h = int(tw + 2 * pad[0] + dot_w), int(th + 2 * pad[1])
        img = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))

        def draw(d: ImageDraw.ImageDraw) -> None:
            d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=h // 2, fill=fill)
            x = 20 + pad[0]
            if dot:
                d.ellipse((x, 20 + h / 2 - 10, x + 20, 20 + h / 2 + 10), fill=dot)
                x += dot_w
            if mixed:
                self.draw_mixed(d, (x, 20 + pad[1] - t), text, mixed, ink)
            else:
                d.text((x - x0, 20 + pad[1] - t), text, font=fnt, fill=ink)

        self.shadowed(img, draw)
        return img

    def frame(self) -> Image.Image:
        return Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))

    # ------------------------------------------------------------ graphics
    def label(self, name: str) -> Image.Image:
        """Single label: bottom-left pill with a dot."""
        s = self.style
        f = self.frame()
        p = self.pill(name, self.latin(46), s.pill, s.ink, dot=s.step)
        f.alpha_composite(p, (round(70 * self.k), self.h - round(90 * self.k) - p.height))
        return f

    def step(self, n: int, text: str) -> Image.Image:
        """Step pill, top-left."""
        f = self.frame()
        p = self.pill(
            f"STEP {n}  ·  {text}", self.latin(40), self.style.step, "white", dot=self.style.accent
        )
        f.alpha_composite(p, (round(60 * self.k), round(50 * self.k)))
        return f

    def list_panel(self) -> Image.Image:
        f = self.frame()
        pw = round(900 * self.k)
        grad = Image.linear_gradient("L").rotate(90).resize((pw, self.h))  # dark left, clear right
        shade = Image.new("RGBA", (pw, self.h), (20, 12, 6, 0))
        shade.putalpha(grad.point(lambda v: int((255 - v) * 0.62)))
        f.alpha_composite(shade, (0, 0))
        return f

    def list_chip(self, i: int, name: str, highlight: bool) -> Image.Image:
        """Chip ``i`` of a two-column list (six rows per column)."""
        s = self.style
        f = self.frame()
        col, row = divmod(i, 6)
        p = self.pill(name, self.latin(38), s.accent if highlight else s.pill, s.ink, pad=(24, 10))
        f.alpha_composite(p, (round((60 + col * 400) * self.k), round((150 + row * 128) * self.k)))
        return f

    def title(self, headline: str, sub: str) -> Image.Image:
        """Hook title: big headline and a red sub pill over a soft dark lower band."""
        s = self.style
        f = self.frame()
        bh = round(460 * self.k)
        band = Image.linear_gradient("L").resize((self.w, bh))
        shade = Image.new("RGBA", (self.w, bh), (15, 8, 4, 0))
        shade.putalpha(band.point(lambda v: int(v * 0.75)))
        f.alpha_composite(shade, (0, self.h - bh))

        def draw(d: ImageDraw.ImageDraw) -> None:
            xy = (round(90 * self.k), self.h - round(330 * self.k))
            runs = self.runs(headline, 118)
            if len(runs) == 1:  # one script: no baseline shift
                d.text(xy, headline, font=runs[0][1], fill=s.accent)
            else:
                self.draw_mixed(d, xy, headline, 118, s.accent)

        self.shadowed(f, draw)
        if sub:
            p = self.pill(sub, self.latin(52), s.red, "white", mixed=52)
            f.alpha_composite(p, (round(75 * self.k), self.h - round(150 * self.k)))
        return f

    def endcard_text(self, lines: list[str], brand: str) -> Image.Image:
        s = self.style
        f = self.frame()

        def draw(d: ImageDraw.ImageDraw) -> None:
            if lines:
                self.draw_mixed(
                    d, (round(110 * self.k), round(120 * self.k)), lines[0], 84, s.accent
                )
            for j, line in enumerate(lines[1:]):
                self.draw_mixed(
                    d, (round(112 * self.k), round((270 + 80 * j) * self.k)), line, 50, "white"
                )
            if brand:
                d.text(
                    (round(112 * self.k), self.h - round(130 * self.k)),
                    brand,
                    font=self.latin(44),
                    fill=s.pill,
                )

        self.shadowed(f, draw)
        return f

    def watermark(self, text: str, y: float, inset: float, opacity: float) -> Image.Image:
        """Light channel name with a soft dark halo, right-aligned ``inset`` in from the right edge,
        centred on ``y`` of the frame height (crop-proof: not in a corner)."""
        f = self.frame()
        wf = self.latin(34)
        tw = wf.getlength(text)
        _, t, _, b = wf.getbbox(text)
        layer = self.frame()
        x = self.w * (1 - inset) - tw
        ty = self.h * y - (t + b) / 2
        ImageDraw.Draw(layer).text((x, ty), text, font=wf, fill=(255, 255, 255, 255))
        soft = self.frame()
        soft.putalpha(
            layer.split()[3]
            .filter(ImageFilter.MaxFilter(5))
            .filter(ImageFilter.GaussianBlur(4))
            .point(lambda a: int(a * 0.55))
        )
        f.alpha_composite(soft, (0, 1))
        layer.putalpha(layer.split()[3].point(lambda a: int(a * opacity)))
        f.alpha_composite(layer)
        return f


def needed(edit: Edit) -> dict[str, Callable[[Painter], Image.Image]]:
    """PNG name -> how to draw it, for every generated graphic the edit refers to."""
    jobs: dict[str, Callable[[Painter], Image.Image]] = {}
    for s in edit.shots:
        if s.label:
            jobs[label_png(s.label)] = partial(Painter.label, name=s.label)
        if s.step:
            jobs[f"step_{s.step}.png"] = partial(Painter.step, n=s.step, text=edit.steps[s.step])
    tc = edit.title_card
    if tc is not None:
        jobs["title.png"] = lambda p: p.title(tc.headline, tc.sub)
    ec = edit.endcard
    if ec is not None:
        jobs[ec.text_png] = lambda p: p.endcard_text(ec.lines, ec.brand)
    lo = edit.list_overlay
    if lo is not None:
        jobs["list_panel.png"] = lambda p: p.list_panel()
        for i, name in enumerate(lo.items):
            jobs[f"list_{i:02d}.png"] = partial(
                Painter.list_chip, i=i, name=name, highlight=name in lo.highlight
            )
    wm = edit.watermark
    if wm is not None and wm.png is None and wm.text:
        jobs["watermark.png"] = lambda p: p.watermark(wm.text, wm.y, wm.inset, wm.opacity)
    return jobs


def gfx_path(edit: Edit, name: str) -> Path:
    """The project's own PNG if it has one, else the generated one under ``out/gfx``."""
    own = edit.gfx / name
    return own if own.exists() else edit.out / "gfx" / name


def watermark_path(edit: Edit) -> Path | None:
    wm = edit.watermark
    if wm is None:
        return None
    return gfx_path(edit, wm.png or "watermark.png")


def ensure_graphics(edit: Edit, force: bool = False) -> list[Path]:
    """Draw every needed PNG the project does not provide. Returns the files written."""
    gen = edit.out / "gfx"
    gen.mkdir(parents=True, exist_ok=True)
    painter = Painter(edit.style, edit.width, edit.height)
    wrote = []
    for name, draw in needed(edit).items():
        if (edit.gfx / name).exists():
            continue
        out = gen / name
        if out.exists() and not force:
            continue
        draw(painter).save(out)
        wrote.append(out)
    missing = sorted({o.png for o in overlays(edit) if not gfx_path(edit, o.png).exists()})
    if missing:
        raise FileNotFoundError(f"overlay PNGs not found in {edit.gfx} or {gen}: {missing}")
    return wrote
