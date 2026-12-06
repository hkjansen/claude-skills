# Subsets LXGW WenKai TC (OFL) to the characters used in the project -> assets/fonts/wb-hand.woff2
#   uv run --with fonttools --with brotli python tools/build-fonts.py   (rerun after any text change)
import glob, os
from fontTools import subset
from fontTools.ttLib import TTFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = ""
for f in glob.glob(os.path.join(ROOT, "compositions", "*.html")) + [os.path.join(ROOT, "tools", "build.py"), os.path.join(ROOT, "tools", "vo_timing.py")]:
    text += open(f, encoding="utf-8").read()
chars = set(text) | set(chr(c) for c in range(0x20, 0x7F)) | set("，。、：；！？「」（）…・％＋－×≠→←↑↓−")
chars = "".join(sorted(c for c in chars if ord(c) >= 0x20))
font = TTFont(os.path.join(ROOT, "assets", "fonts-src", "LXGWWenKaiTC-Medium.ttf"))
opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["*"]
s = subset.Subsetter(opts); s.populate(text=chars); s.subset(font)
font.flavor = "woff2"; out = os.path.join(ROOT, "assets", "fonts", "wb-hand.woff2"); font.save(out)
print(len(chars), "chars ->", os.path.getsize(out) // 1024, "KB")
