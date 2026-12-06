# Builds index.html + compositions/captions.html from the script below (single source of truth for timing).
#   python3 tools/build.py
# Doodle Story 9:16. Each scene = one sub-composition (compositions/sN.html). Scenes are written against
# DESIGN cues (computed here from the narration); once the voice-over is recorded, tools/vo_timing.py maps
# every design cue to the moment it is spoken and assets/wb.js warps each scene's animation onto it.
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
HANDLE = "@janstechblog"
SERIES = "Doodle Story"
MAX_TOTAL = 150  # seconds; Doodle Story cap is 2.5 minutes

# (scene id, source line shown under the captions, narration lines in Standard Written Chinese)
# Prefix a line with "@@" when the board itself shows that exact sentence: it is timed and narrated
# (and kept in SRT/VO script) but not drawn as a caption.
SCENES = [
    ("s0", "來源：<出處>，<日期>", [
        "<hook line 1>",
        "@@<a sentence the board writes out verbatim>",
        "<hook line 3>",
    ]),
    ("s1", "來源：<出處>，<日期>", ["<line>", "<line>"]),
    # ... one tuple per scene; the last is the sources card ...
    ("s7", "", ["這次的出處都列在這裡，", "也會放在說明欄。"]),
]
TAIL = {}  # optional per-scene hold after the last line, e.g. {"s7": 4.2}; default 1.2
MAXLEN = 18  # characters per caption line at 52px inside 1080px
PAUSE = 0.35  # gap between lines


def weight(s):
    w = 0.0
    for ch in s:
        if re.match(r"[㐀-鿿]", ch):
            w += 1
        elif ch.isalnum():
            w += 0.5
    return w


def split(line):
    if len(line) <= MAXLEN:
        return [line]
    cuts = [m.end() for m in re.finditer(r"[，；：。？]", line) if 4 < m.end() < len(line) - 2]
    if not cuts:
        return [line]
    mid = len(line) / 2
    c = min(cuts, key=lambda i: abs(i - mid))
    return split(line[:c]) + split(line[c:])


FAST = {"s0"}  # the hook is read briskly; everything after it is unhurried


def dur(s, sid=""):
    if sid in FAST:
        return max(1.5, weight(s) / 4.8 + 0.45)
    return max(2.2, weight(s) / 3.7 + 0.7)


cues, durs, caps, starts = {}, {}, [], {}
t = 0.0
for sid, _, lines in SCENES:
    starts[sid] = round(t, 3)
    local = 0.0
    cues[sid] = []
    for line in lines:
        cues[sid].append(round(local, 3))
        hidden = line.startswith("@@")
        for part in split(line[2:] if hidden else line):
            d = dur(part, sid)
            caps.append((round(t + local, 3), round(d, 3), part.rstrip("，；、"), hidden))
            local += d
        local += 0.15 if sid in FAST else PAUSE
    local += TAIL.get(sid, 1.2)
    durs[sid] = round(local, 3)
    t += local
TOTAL = round(t, 3)

# ---- real timing from the recorded voice-over (design cues above stay the scenes' drawing reference) ----
try:
    from vo_timing import VO  # filled in after the voice-over is recorded (see SKILL.md, phase 8)
except ImportError:
    VO = {}
real, rstarts, rcaps = {}, {}, []
t = 0.0
for sid, _, _ in SCENES:
    rstarts[sid] = round(t, 3)
    if sid in VO:
        v = VO[sid]
        rdur = round(v["vo"] + v["tail"], 3)
        real[sid] = {"anchors": v["anchors"], "dur": rdur}
        cs = v["caps"]
        for i, (cst, txt, hidden) in enumerate(cs):
            end = cs[i + 1][0] - 0.08 if i + 1 < len(cs) else v["vo"] + 0.3
            rcaps.append((round(t + cst, 3), round(end - cst, 3), txt.rstrip("，；、"), hidden))
    else:  # no voice for this scene: keep its designed length
        rdur = durs[sid]
        real[sid] = {"anchors": cues[sid], "dur": rdur}
        if not VO:  # nothing recorded yet: captions on the scripted (design) timing
            d0 = starts[sid]
            rcaps += [(round(t + c[0] - d0, 3),) + tuple(c[1:]) for c in caps if d0 - 0.01 <= c[0] < d0 + durs[sid] - 0.01]
        # once a voice-over exists, unvoiced scenes (e.g. the sources card) carry no captions
    t += rdur
RTOTAL = round(t, 3)
design_cues, design_durs = cues, durs
starts, caps, TOTAL = rstarts, rcaps, RTOTAL
durs = {sid: real[sid]["dur"] for sid in real}

hosts = "\n".join(
    f'      <div id="{sid}-host" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
    f'data-start="{starts[sid]}" data-duration="{durs[sid]}" data-track-index="1" data-width="{W}" data-height="{H}"></div>'
    for sid, _, _ in SCENES
)
capdivs = "\n".join(
    f'        <div id="cap-{i:02d}" class="cap clip" data-start="{s}" data-duration="{d}" data-track-index="0"><span>{txt}</span></div>'
    for i, (s, d, txt, hidden) in enumerate(caps) if not hidden
)
srcdivs = "\n".join(
    f'        <div id="src-{sid}" class="src clip" data-start="{starts[sid]}" data-duration="{durs[sid]}" data-track-index="1"><span>{src}</span></div>'
    for sid, src, _ in SCENES if src
)
audios = "\n".join(
    f'      <audio id="vo-{sid}" src="assets/vo/{sid}.m4a" data-start="{starts[sid]}" data-duration="{VO[sid]["vo"]}" data-track-index="5" data-volume="1"></audio>'
    for sid, _, _ in SCENES if sid in VO
)
cap_html = f"""<!doctype html>
<html>
  <head><meta charset="UTF-8" /></head>
  <body>
    <!-- generated by tools/build.py -->
    <template>
      <style>
        #captions-root {{ position: absolute; inset: 0; }}
      </style>
      <div id="captions-root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{capdivs}
{srcdivs}
      </div>
      <script>
        window.__timelines["captions"] = gsap.timeline({{ paused: true }});
      </script>
    </template>
  </body>
</html>
"""
open(os.path.join(ROOT, "compositions", "captions.html"), "w", encoding="utf-8").write(cap_html)

html = f"""<!doctype html>
<html lang="zh-Hant">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <!-- generated by tools/build.py: edit the script there, not here -->
    <link rel="stylesheet" href="assets/wb.css" />
    <script src="assets/vendor/gsap.min.js"></script>
    <script>
      window.WB_W = {W}; window.WB_H = {H};
      window.WB_CUES = {json.dumps(design_cues)};
      window.WB_DUR = {json.dumps(design_durs)};
      window.WB_REAL = {json.dumps(real)};
    </script>
    <script src="assets/wb.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #ffffff; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      <div id="board" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="0"></div>
      <div id="series" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="3">{SERIES}</div>
      <div id="handle" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="4">{HANDLE}</div>
{hosts}
{audios}
      <div id="captions-host" data-composition-id="captions" data-composition-src="compositions/captions.html" data-track-kind="captions" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-width="{W}" data-height="{H}"></div>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
json.dump({"starts": starts, "durs": durs, "cues": {k: real[k]["anchors"] for k in real}, "design_cues": design_cues,
           "total": TOTAL, "captions": caps, "voiced": sorted(VO),
           "sources": {sid: src for sid, src, _ in SCENES}},
          open(os.path.join(ROOT, "tools", "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", TOTAL, "s |", len(caps), "captions", "| voice-over:", "yes" if VO else "no (design timing)")
if TOTAL > MAX_TOTAL:
    print(f"WARNING: {TOTAL}s is over the {MAX_TOTAL}s cap: trim narration or tails")
for sid, _, _ in SCENES:
    print(sid, "start", starts[sid], "dur", durs[sid], "anchors", real[sid]["anchors"], "design", design_cues[sid])
