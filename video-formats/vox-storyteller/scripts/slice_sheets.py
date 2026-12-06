"""Slice Codex object sheets into transparent, trimmed cut-outs in <project>/assets/img/.

  uv run --with pillow python <skill>/scripts/slice_sheets.py <project>

Reads <project>/assets/img/raw/sheets.json:
  {"sheet-a.png": {"xs": [0, 768, 1536], "ys": [0, 512, 1024], "names": ["phone", "dish", "terrace", "notes"]}}
xs / ys are the column and row cut lines in pixels; names run left to right, top to bottom. Start from even
splits, then move a line by eye when an object leaks into its neighbour's cell (look at every cut-out).
"""
import json, os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1])
RAW = os.path.join(ROOT, "assets/img/raw")
cfg = json.load(open(os.path.join(RAW, "sheets.json")))
tmp = os.path.join(ROOT, "assets/img/_cell.png")
for sheet, c in cfg.items():
    im = Image.open(os.path.join(RAW, sheet)).convert("RGB")
    xs, ys, names = c["xs"], c["ys"], c["names"]
    cols = len(xs) - 1
    for i, name in enumerate(names):
        r, k = divmod(i, cols)
        im.crop((xs[k], ys[r], xs[k + 1], ys[r + 1])).save(tmp)
        out = os.path.join(ROOT, f"assets/img/{name}.png")
        subprocess.run([sys.executable, os.path.join(HERE, "cutout.py"), tmp, out], check=True)
        cut = Image.open(out)
        bbox = cut.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
        if not bbox:
            print(name, "EMPTY: check the cut lines"); continue
        cut = cut.crop((max(bbox[0] - 4, 0), max(bbox[1] - 4, 0), min(bbox[2] + 4, cut.width), min(bbox[3] + 4, cut.height)))
        cut.save(out)
        print(f"{name:14s} {cut.size}")
os.remove(tmp)
