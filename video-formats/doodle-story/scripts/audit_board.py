# Flag board text that repeats the caption it appears with (Doodle Story rule: the board never repeats the caption).
#   python3 audit_board.py <project dir> [--n 4]
# Pulls every S.text("...") / S.stamp("...") string from compositions/sN.html and compares it with that scene's
# captions (tools/timing.json, built by tools/build.py). Any shared run of >= n characters is reported
# (short Latin-only runs such as brand names or prices are ignored).
import glob, json, os, re, sys

proj = sys.argv[1]; n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 4
d = json.load(open(os.path.join(proj, "tools/timing.json"), encoding="utf-8"))
norm = lambda s: re.sub(r"[\s，。、：；！？「」（）…・,.!?:;'\"]", "", s)
hits = 0
for path in sorted(glob.glob(os.path.join(proj, "compositions/s*.html"))):
    sid = os.path.basename(path)[:-5]
    if sid not in d["starts"]: continue
    st, en = d["starts"][sid], d["starts"][sid] + d["durs"][sid]
    caps = [c[2] for c in d["captions"] if st - 0.01 <= c[0] < en - 0.01 and not c[3]]
    board = re.findall(r'S\.(?:text|stamp)\(\s*"([^"]+)"', open(path, encoding="utf-8").read())
    for b in board:
        nb = norm(b)
        for c in caps:
            nc = norm(c)
            common = max((nb[i:j] for i in range(len(nb)) for j in range(i + n, len(nb) + 1) if nb[i:j] in nc), key=len, default="")
            # proper nouns / numbers in Latin script (Uber, $5.69, 2026) are fine to share
            if common and not (common.isascii() and len(common) < 8):
                hits += 1
                print(f"{sid}: board 「{b}」 repeats caption 「{c}」 (shared: {common})")
print("clean" if not hits else f"{hits} overlap(s): reword the board label, show a number/visual instead, or hide that caption with @@")
