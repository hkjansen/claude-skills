"""Black-and-white halftone for real photos, so they sit with the Codex halftone cut-outs on the board.

  uv run --with pillow python <skill>/scripts/halftone.py in.png out.png [--cell 8] [--scale 3] [--red-mix 0]

Give it a photo already cut out (transparent background, e.g. `npx hyperframes remove-background` or
cutout.py); the alpha is kept. --red-mix lifts red kit/clothing towards mid-grey so it doesn't go black.
Use only photos whose licence allows it, and credit them on screen and in the description.
"""
import argparse
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps


def halftone(im, scale=3, cell=8, red_mix=0.0, gamma=0.8, contrast=1.25):
    big = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    rgb = big.convert("RGB")
    g = ImageOps.grayscale(rgb)
    if red_mix:
        g = Image.blend(g, rgb.split()[0], red_mix)
    g = ImageOps.autocontrast(g, cutoff=1).point(lambda v: int(255 * (v / 255) ** gamma))
    g = ImageEnhance.Contrast(g).enhance(contrast)
    rot = g.rotate(45, expand=True, fillcolor=255)
    dots = Image.new("L", rot.size, 255)
    d = ImageDraw.Draw(dots)
    px = rot.load()
    for y in range(0, rot.size[1], cell):
        for x in range(0, rot.size[0], cell):
            v = px[min(x + cell // 2, rot.size[0] - 1), min(y + cell // 2, rot.size[1] - 1)]
            r = ((1 - v / 255) ** 0.9) * cell * 0.72
            if r > 0.5:
                d.ellipse((x + cell / 2 - r, y + cell / 2 - r, x + cell / 2 + r, y + cell / 2 + r), fill=0)
    dots = dots.rotate(-45, expand=True, fillcolor=255)
    l, t = (dots.size[0] - big.width) // 2, (dots.size[1] - big.height) // 2
    dots = dots.crop((l, t, l + big.width, t + big.height))
    return Image.merge("RGBA", (dots, dots, dots, big.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--scale", type=int, default=3); ap.add_argument("--cell", type=int, default=8)
    ap.add_argument("--red-mix", type=float, default=0.0)
    a = ap.parse_args()
    halftone(Image.open(a.src).convert("RGBA"), a.scale, a.cell, a.red_mix).save(a.dst)
