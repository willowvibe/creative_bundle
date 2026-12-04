"""Overlay graphics for the laddu video (PIL + raqm for Telugu shaping) -> gfx/*.png, 1920x1080 RGBA.

DeveeKitchen palette: turmeric #FFD34D, terracotta #A8452F, cream #F3DDA8, red #E0283F.
Labels are English names only; Telugu only in the hook title and end card (channel rule).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "gfx"
NOTO = "/usr/share/fonts/truetype/noto/"
LATIN_B = NOTO + "NotoSans-Bold.ttf"
TELUGU_B = NOTO + "NotoSansTelugu-Bold.ttf"
W, H = 1920, 1080
TURMERIC, TERRACOTTA, CREAM, RED, INK = "#FFD34D", "#A8452F", "#F3DDA8", "#E0283F", "#2B1A10"

INGREDIENTS = ["Almonds", "Peanuts", "Pumpkin seeds", "Sunflower seeds", "Chia seeds", "Cashews", "Poha",
               "Makhana", "Black sesame", "Dry coconut", "Ghee", "Jaggery"]
STEPS = {1: "Soak & peel almonds", 2: "Dry roast, one by one", 3: "Grind coarse", 4: "Jaggery & shape"}


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def runs(text: str, size: int):
    """Split text into (substring, font) runs: Telugu letters in Noto Sans Telugu, the rest in Noto Sans."""
    out: list[list] = []
    for ch in text:
        tel = "\u0c00" <= ch <= "\u0c7f"
        kind = "t" if tel else ("s" if ch == " " else "l")
        if out and (kind == "s" or out[-1][1] == kind):
            out[-1][0] += ch
        else:
            out.append([ch, kind])
    return [(t, font(TELUGU_B if k == "t" else LATIN_B, size)) for t, k in out]


def mixed_width(text: str, size: int) -> float:
    return sum(f.getlength(t) for t, f in runs(text, size))


def draw_mixed(d: ImageDraw.ImageDraw, xy, text: str, size: int, fill) -> None:
    x, y = xy
    ref = font(LATIN_B, size)
    for t, f in runs(text, size):
        # align baselines: Telugu font has a taller ascent than Noto Sans
        dy = ref.getmetrics()[0] - f.getmetrics()[0]
        d.text((x, y + dy), t, font=f, fill=fill)
        x += f.getlength(t)


def shadowed(canvas: Image.Image, box_draw) -> None:
    """Draw via box_draw on a layer, add a soft drop shadow under it, composite onto canvas."""
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    box_draw(ImageDraw.Draw(layer))
    alpha = layer.split()[3]
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow.putalpha(alpha.point(lambda a: int(a * 0.45)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    canvas.alpha_composite(shadow, (0, 6))
    canvas.alpha_composite(layer)


def pill(text: str, fnt, fill: str, ink: str, pad=(30, 14), dot: str | None = None, mixed: int = 0) -> Image.Image:
    l, t, r, b = fnt.getbbox("Ag" if mixed else text)
    tw, th = (mixed_width(text, mixed) if mixed else r - l), b - t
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
            draw_mixed(d, (x, 20 + pad[1] - t), text, mixed, ink)
        else:
            d.text((x - l, 20 + pad[1] - t), text, font=fnt, fill=ink)

    shadowed(img, draw)
    return img


def main() -> None:
    OUT.mkdir(exist_ok=True)
    chip_f = font(LATIN_B, 46)
    # Single ingredient label: bottom-left, turmeric dot.
    for name in INGREDIENTS:
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        p = pill(name, chip_f, CREAM, INK, dot=TERRACOTTA)
        frame.alpha_composite(p, (70, H - 90 - p.height))
        frame.save(OUT / f"label_{name.lower().replace(' ', '_')}.png")
    # Ingredient list chips for beat 2 (two columns on a soft left panel), one PNG per chip position.
    small = font(LATIN_B, 38)
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = Image.linear_gradient("L").rotate(90).resize((900, H))  # dark at left, clear at right
    shade = Image.new("RGBA", (900, H), (20, 12, 6, 0))
    shade.putalpha(grad.point(lambda v: int((255 - v) * 0.62)))
    panel.alpha_composite(shade, (0, 0))
    panel.save(OUT / "list_panel.png")
    for i, name in enumerate(INGREDIENTS):
        col, row = divmod(i, 6)
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        p = pill(name, small, TURMERIC if name in ("Ghee", "Jaggery") else CREAM, INK, pad=(24, 10))
        frame.alpha_composite(p, (60 + col * 400, 150 + row * 128))
        frame.save(OUT / f"list_{i:02d}.png")
    # Step pills: top-left.
    step_f = font(LATIN_B, 40)
    for n, text in STEPS.items():
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        p = pill(f"STEP {n}  ·  {text}", step_f, TERRACOTTA, "white", pad=(30, 14), dot=TURMERIC)
        frame.alpha_composite(p, (60, 50))
        frame.save(OUT / f"step_{n}.png")
    # Hook title (Telugu headline + Telugu/English sub), lower third with a soft dark band.
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    band = Image.linear_gradient("L").resize((W, 460))
    shade = Image.new("RGBA", (W, 460), (15, 8, 4, 0))
    shade.putalpha(band.point(lambda v: int(v * 0.75)))
    frame.alpha_composite(shade, (0, H - 460))
    big, sub = font(TELUGU_B, 118), font(TELUGU_B, 52)

    def title(d: ImageDraw.ImageDraw) -> None:
        d.text((90, H - 330), "డ్రై ఫ్రూట్స్ లడ్డూ", font=big, fill=TURMERIC)

    shadowed(frame, title)
    p = pill("Sugar లేదు  •  బెల్లం మాత్రమే", font(LATIN_B, 52), RED, "white", pad=(30, 14), mixed=52)
    frame.alpha_composite(p, (75, H - 150))
    frame.save(OUT / "title.png")
    # End card background over a photo is built in build.py; this is the text layer.
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    endf, brand = font(TELUGU_B, 84), font(LATIN_B, 44)

    def end(d: ImageDraw.ImageDraw) -> None:
        draw_mixed(d, (110, 120), "మీరు కూడా try చేయండి!", 84, TURMERIC)
        draw_mixed(d, (112, 270), "ఎలా వచ్చిందో comment లో చెప్పండి", 50, "white")
        d.text((112, H - 130), "DeveeKitchen", font=brand, fill=CREAM)

    shadowed(frame, end)
    frame.save(OUT / "endcard_text.png")
    # Channel watermark (owner rule 2026-12-04: every YouTube video): light, bottom-right, off the end card.
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wf = font(LATIN_B, 34)
    text = "DeveeKitchen"
    tw = wf.getlength(text)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((W - 56 - tw, H - 82), text, font=wf, fill=(255, 255, 255, 255))
    soft = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    soft.putalpha(layer.split()[3].filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4))
                  .point(lambda a: int(a * 0.55)))
    frame.alpha_composite(soft, (0, 1))                      # soft dark halo so it reads on light powder/steel
    layer.putalpha(layer.split()[3].point(lambda a: int(a * 0.38)))
    frame.alpha_composite(layer)
    frame.save(OUT / "watermark.png")
    print("wrote", len(list(OUT.glob("*.png"))), "PNGs to", OUT)


if __name__ == "__main__":
    main()
