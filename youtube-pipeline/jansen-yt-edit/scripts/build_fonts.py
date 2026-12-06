# Subsets Noto Sans TC to the characters used in index.html + compositions/*.html -> assets/fonts/noto-tc-<w>.woff2
#   cd <hf-project> && uv run --with fonttools --with brotli python <skill>/scripts/build_fonts.py   (after every build / text change)
# Inter and JetBrains Mono are bundled with HyperFrames and resolve by name.
import glob, os
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.getcwd()
NOTO = os.path.expanduser("~/Documents/Cowork/01_Active Projects/motion graphics/cheatsheet/NotoSansTC.ttf")
text = ""
for f in [os.path.join(ROOT, "index.html")] + glob.glob(os.path.join(ROOT, "compositions", "**", "*.html"), recursive=True):
    text += open(f, encoding="utf-8").read()
chars = set(text) | set(chr(c) for c in range(0x20, 0x7F)) | set("，。、：；！？「」『』（）…·％＋－／→✓✕")
chars = "".join(sorted(c for c in chars if ord(c) >= 0x20))
for w in (400, 500, 700, 900):
    font = instancer.instantiateVariableFont(TTFont(NOTO), {"wght": w})
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["*"]
    s = subset.Subsetter(opts); s.populate(text=chars); s.subset(font)
    os.makedirs(os.path.join(ROOT, "assets", "fonts"), exist_ok=True)
    font.flavor = "woff2"; out = os.path.join(ROOT, "assets", "fonts", f"noto-tc-{w}.woff2"); font.save(out)
    print(os.path.basename(out), os.path.getsize(out) // 1024, "KB")
print(len(chars), "chars")
