"""Edge flood-fill cut-out for objects on white paper: only white connected to the border becomes transparent,
so white inside the object (screens, signs, paper) stays.   uv run --with pillow python cutout.py in.png out.png
"""
import sys
from collections import deque
from PIL import Image, ImageFilter

im = Image.open(sys.argv[1]).convert("RGBA")
W, H = im.size
px = im.load()
bg = lambda p: p[0] > 232 and p[1] > 232 and p[2] > 228 and max(p[:3]) - min(p[:3]) < 22
mask = Image.new("L", (W, H), 255)
mp = mask.load()
q = deque([(x, y) for x in range(W) for y in (0, H - 1)] + [(x, y) for y in range(H) for x in (0, W - 1)])
seen = set()
while q:
    x, y = q.popleft()
    if (x, y) in seen or not (0 <= x < W and 0 <= y < H):
        continue
    seen.add((x, y))
    if not bg(px[x, y]):
        continue
    mp[x, y] = 0
    q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
mask = mask.filter(ImageFilter.GaussianBlur(0.8))
im.putalpha(mask)
im.save(sys.argv[2])
