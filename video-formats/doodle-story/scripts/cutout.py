# Turn white-background line art (Codex output) into a transparent PNG for the board.
#   uv run --with pillow --with numpy --with scipy python cutout.py IN.png OUT.png [--size 900] [--sides tlrb] [--close 3]
# --sides: which image edges count as "outside". Use "t" for half-body characters (body runs off the bottom/sides),
#          "tl" for the marker hand (enters from bottom-right), "tlrb" for free-standing objects.
# Interior whites stay opaque (so the hand hides strokes it passes over); --close bridges small gaps in outlines.
import argparse
import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--size", type=int, default=900)
ap.add_argument("--sides", default="tlrb")
ap.add_argument("--close", type=int, default=3)
a = ap.parse_args()

im = Image.open(a.src).convert("RGB"); im.thumbnail((a.size, a.size), Image.LANCZOS)
rgb = np.asarray(im).astype(np.float32); lum = rgb.mean(axis=2); light = lum > 200
dark = ndimage.binary_dilation(~light, iterations=a.close)
lab, _ = ndimage.label(~dark)
edges = [x for s, x in (("t", lab[0]), ("b", lab[-1]), ("l", lab[:, 0]), ("r", lab[:, -1])) if s in a.sides]
border = set(np.unique(np.concatenate(edges))) - {0}
bg = ndimage.binary_dilation(np.isin(lab, list(border)), iterations=a.close) & light
edge = (~bg) & ndimage.binary_dilation(bg, iterations=2)
ink = np.clip((255 - lum) / 255 * 1.5, 0, 1) * 255
alpha = np.where(bg, 0, 255).astype(np.float32); alpha = np.where(edge, ink, alpha)
out = np.where((bg | edge)[..., None], np.full_like(rgb, 20), rgb)
Image.fromarray(np.dstack([out, alpha]).astype(np.uint8), "RGBA").save(a.dst, optimize=True)
print(a.dst, im.size, f"background {bg.mean():.0%}")
