"""Lay out the collage board, camera, panels, captions host and audio from assets/audio/vo-timing.json.

  python3 <skill>/scripts/scaffold.py <project> --title "How X got Y" --accent "#37003c" --accent2 "#00ff85"
          [--music <file.mp3> --music-volume 0.07] [--move 0.9]

- index.html: rewritten every run. Panels snake across the board 4 per row; seams sit 0.15 s after each chapter's
  last word, so the 0.9 s camera move lands inside the chapter breath. Anything between the decor:begin/end and
  sfx:begin/end markers of an existing index.html is kept.
- compositions/cNN-<slug>.html: created once from templates/chapter.html with that chapter's beats listed as
  comments. On later runs only the `const S`, `const D` lines and the background's data-duration are updated,
  so the scene work is kept. Beats are absolute VO seconds: after a re-voice, re-time them against the new beats.
- Copies the Anton font and the SFX into assets/ if missing; --music lays the track end to end under the film.
Run build_captions.py too (it writes compositions/captions.html).
"""
import argparse, glob, json, math, os, re, shutil, subprocess

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--title", default="Vox explainer")
ap.add_argument("--accent", default="#37003c", help="the film's one accent colour (figures, the cord)")
ap.add_argument("--accent2", default="#00ff85", help="underline colour under accent figures")
ap.add_argument("--music", help="music bed file; copied to assets/audio/music.mp3")
ap.add_argument("--music-volume", type=float, default=0.07)
ap.add_argument("--move", type=float, default=0.9, help="camera move between panels, seconds")
a = ap.parse_args()

ROOT = os.path.abspath(a.project)
tm = json.load(open(os.path.join(ROOT, "assets/audio/vo-timing.json")))
chs = tm["chapters"]
DUR = math.ceil(tm["duration"] * 10) / 10
MOVE = a.move
probe = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                       capture_output=True, text=True).stdout.strip())
VO_DUR = math.floor(probe(os.path.join(ROOT, "assets/audio/vo.mp3")) * 100) / 100
fmt = lambda x: f"{x:.2f}".rstrip("0").rstrip(".") if x != int(x) else f"{x:.1f}"

# ---------- timing: seams and panel windows ----------
seams = [0.0] + [round(chs[i - 1]["end"] + 0.15, 2) for i in range(1, len(chs))]
starts = seams
ends = [seams[i + 1] + MOVE for i in range(len(chs) - 1)] + [DUR]
durs = [round(e - s, 2) for s, e in zip(starts, ends)]

# ---------- board layout: 4 panels per row, snaking ----------
COLS, DX, DY, M0 = 4, 2200, 1400, 300
ROT = [0, 1.1, -0.9, 0.8, -1, 0.7, -0.6, 1, -0.8, 0.9, -0.7, 0.6, -1.1, 0.8, -0.9, 1]
pos = []
for i, c in enumerate(chs):
    r, k = divmod(i, COLS)
    col = k if r % 2 == 0 else COLS - 1 - k
    rot = 0 if i in (0, len(chs) - 1) else ROT[i % len(ROT)]
    pos.append((M0 + col * DX + (20 * (i % 3)), M0 + r * DY + (60 if i % 2 else 0), rot))
rows = math.ceil(len(chs) / COLS)
BW = M0 * 2 + (COLS - 1) * DX + 1920 + 60
BH = M0 * 2 + (rows - 1) * DY + 1080 + 60
centres = [(x + 960, y + 540) for x, y, _ in pos]
cord = "M " + " L ".join(f"{x} {y}" for x, y in centres)


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:24].strip("-") or "chapter"


panel_css = "\n".join(f"      #{c['id']} {{ left: {x}px; top: {y}px; transform: rotate({r}deg); }}"
                      for c, (x, y, r) in zip(chs, pos))
files = {}
for c in chs:
    found = glob.glob(os.path.join(ROOT, f"compositions/{c['id']}-*.html"))
    files[c["id"]] = os.path.basename(found[0]) if found else f"{c['id']}-{slug(c['title'])}.html"
panels = "\n".join(
    f'          <div class="panel" id="{c["id"]}" data-composition-id="{c["id"]}" data-composition-src="compositions/{files[c["id"]]}" '
    f'data-start="{fmt(s)}" data-duration="{fmt(d)}" data-track-index="{1 + i % 2}" data-track-kind="graphics" '
    f'data-width="1920" data-height="1080"></div>'
    for i, (c, s, d) in enumerate(zip(chs, starts, durs)))
tape = "\n".join(f'          <div class="btape" style="left:{x + (1700 if i % 2 else -60)}px;top:{y - 30}px;transform:rotate({-7 if i % 2 else 6}deg)"></div>'
                 for i, (x, y, _) in enumerate(pos) if i % 2 == 1 or i == 0)
whoosh = "\n".join(f'      <audio id="sfx-w{i:02d}" src="assets/audio/whoosh.mp3" data-start="{fmt(round(s - 0.1, 2))}" '
                   f'data-duration="0.7" data-track-index="11" data-volume="{0.3 if i % 2 else 0.22}"></audio>'
                   for i, s in enumerate(seams[1:], 1))

music = ""
if a.music:
    dst = os.path.join(ROOT, "assets/audio/music.mp3")
    if os.path.abspath(a.music) != dst:
        shutil.copy(a.music, dst)
    mlen = probe(dst)
    t, n, rows_m = 0.0, 1, []
    while t < DUR - 0.05:
        d = round(min(mlen, DUR - t), 2)
        rows_m.append(f'      <audio id="music-{n}" src="assets/audio/music.mp3" data-start="{fmt(round(t, 2))}" '
                      f'data-duration="{fmt(d)}" data-track-index="9" data-volume="{a.music_volume}"></audio>')
        t += mlen; n += 1
    music = "\n".join(rows_m)

old = open(os.path.join(ROOT, "index.html")).read() if os.path.exists(os.path.join(ROOT, "index.html")) else ""


def keep(name, default):
    m = re.search(rf"<!-- {name}:begin.*?-->\n(.*?)\n?\s*<!-- {name}:end -->", old, re.S)
    return m.group(1).rstrip() if m else default


html = open(os.path.join(SKILL, "templates/index.html")).read()
for k, v in {
    "{{TITLE}}": a.title, "{{ACCENT}}": a.accent, "{{ACCENT2}}": a.accent2, "{{DURATION}}": fmt(DUR), "{{VO_DUR}}": fmt(min(VO_DUR, DUR)),
    "{{BOARD_W}}": str(BW), "{{BOARD_H}}": str(BH), "{{PANEL_CSS}}": panel_css, "{{CORD}}": cord,
    "{{DECOR}}": keep("decor", tape), "{{PANELS}}": panels, "{{MUSIC}}": music, "{{WHOOSH}}": whoosh,
    "{{SFX}}": keep("sfx", ""), "{{MOVE}}": str(MOVE),
    "{{CAMERA_P}}": "{\n        " + ", ".join(f'{c["id"]}: [{x}, {y}, {r}]' for c, (x, y, r) in zip(chs, pos)) + ",\n      }",
    "{{SEAMS}}": "[" + ", ".join(f'["{c["id"]}", {fmt(s)}]' for c, s in zip(chs[1:], seams[1:])) + "]",
}.items():
    html = html.replace(k, v)
open(os.path.join(ROOT, "index.html"), "w").write(html)

# ---------- chapter compositions ----------
BGS = ["", "slate", "yellow", "sky"]
tpl = open(os.path.join(SKILL, "templates/chapter.html")).read()
os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for i, (c, s, d) in enumerate(zip(chs, starts, durs)):
    path = os.path.join(ROOT, "compositions", files[c["id"]])
    if os.path.exists(path):
        src = open(path).read()
        src = re.sub(r"const S = [\d.]+;", f"const S = {fmt(s)};", src)
        src = re.sub(r"const D = [\d.]+;", f"const D = {fmt(d)};", src)
        src = re.sub(rf'(id="{c["id"]}-bg"[^>]*data-duration=")[\d.]+', rf"\g<1>{fmt(d)}", src)
        open(path, "w").write(src)
        print("updated ", files[c["id"]], f"S={fmt(s)} D={fmt(d)}")
        continue
    beats = []
    for sent in c["sentences"]:
        for p in sent["phrases"]:
            beats.append(f"          // {p['start']:8.2f}  {p['text']}")
    first = c["sentences"][0]["start"] if c["sentences"] else s + 1
    out = tpl
    for k, v in {"{{ID}}": c["id"], "{{BG}}": BGS[i % len(BGS)], "{{S}}": fmt(s), "{{D}}": fmt(d),
                 "{{KICKER}}": f"Chapter {i}" if i else c["title"], "{{TITLE}}": c["title"],
                 "{{BEATS}}": "\n".join(beats), "{{FIRST}}": fmt(round(max(s + MOVE, first - 0.6), 2)),
                 "{{SECOND}}": fmt(round(max(s + MOVE + 0.3, first), 2))}.items():
        out = out.replace(k, v)
    open(path, "w").write(out)
    print("created ", files[c["id"]], f"S={fmt(s)} D={fmt(d)}")

# ---------- assets ----------
for src, dst in [("assets/fonts/anton-400.woff2", "assets/fonts/anton-400.woff2")] + \
        [(f"assets/sfx/{n}.mp3", f"assets/audio/{n}.mp3") for n in ("whoosh", "thud", "rip", "tick")]:
    d = os.path.join(ROOT, dst)
    if not os.path.exists(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy(os.path.join(SKILL, src), d)

print(f"\nindex.html: {len(chs)} panels, board {BW}x{BH}, duration {fmt(DUR)} s")
print("seams:", ", ".join(f"{c['id']} {fmt(s)}" for c, s in zip(chs[1:], seams[1:])))
