"""Write compositions/captions.html and captions.srt from assets/audio/vo-timing.json.

  python3 <skill>/scripts/build_captions.py <project> [--max-words 12] [--display tools/display.json]

One cue per sentence; a long sentence is split at its " / " beats into chunks of at most --max-words words, and a
single long beat is split near the middle (preferring a comma). Captions show the {shown|...} text from SCRIPT.md,
so numbers read as figures. --display is an optional JSON list of [spoken, shown] pairs for scripts written
without {shown|spoken} markup.
"""
import argparse, html, json, os

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--max-words", type=int, default=12)
ap.add_argument("--display")
a = ap.parse_args()
ROOT = os.path.abspath(a.project)
data = json.load(open(os.path.join(ROOT, "assets/audio/vo-timing.json")))
DISPLAY = json.load(open(os.path.join(ROOT, a.display))) if a.display else []
MAX = a.max_words


def display(t):
    for spoken, shown in DISPLAY:
        t = t.replace(spoken, shown)
    return t


caps = []
for ch in data["chapters"]:
    sents = ch["sentences"]
    for si, s in enumerate(sents):
        nxt = sents[si + 1]["start"] if si + 1 < len(sents) else s["end"] + 1.2
        chunks, cur = [], []
        for p in s["phrases"]:
            if cur and sum(len(x["text"].split()) for x in cur) + len(p["text"].split()) > MAX:
                chunks.append(cur); cur = []
            cur.append(p)
        chunks.append(cur)
        for ci, c in enumerate(chunks):
            start = c[0]["start"]
            end = chunks[ci + 1][0]["start"] if ci + 1 < len(chunks) else min(s["end"] + 0.3, nxt - 0.05)
            text = display(" ".join(p["text"] for p in c))
            words = text.split()
            if len(words) <= MAX + 1:
                caps.append((start, end, text))
                continue
            # one long beat: split near the middle, preferring a word that ends with a comma; time by character share
            mid = len(words) // 2
            cands = [i for i in range(5, len(words) - 4) if words[i - 1].endswith(",")]
            best = min(cands, key=lambda i: abs(i - mid)) if cands else None
            cut = best if best is not None and abs(best - mid) <= 4 else mid
            first, second = " ".join(words[:cut]), " ".join(words[cut:])
            split_t = start + (end - start) * len(first) / len(text)
            caps += [(start, split_t, first), (split_t, end, second)]

rows = [f'        <div class="cap clip" id="cap-{i + 1:03d}" data-start="{st:.2f}" data-duration="{en - st:.2f}" '
        f'data-track-index="0"><span>{html.escape(tx)}</span></div>' for i, (st, en, tx) in enumerate(caps)]

out = f"""<!doctype html>
<html>
  <head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>
        #captions-root {{ position: absolute; inset: 0; pointer-events: none; }}
        .cap {{ position: absolute; left: 0; right: 0; bottom: 64px; display: flex; justify-content: center; }}
        .cap span {{ max-width: 1500px; padding: 8px 26px 10px; background: rgba(21, 19, 15, 0.88); color: #fff; font-family: "Oswald", sans-serif; font-weight: 500; font-size: 40px; line-height: 1.3; text-align: center; }}
      </style>
      <div id="captions-root" data-composition-id="captions" data-width="1920" data-height="1080">
{chr(10).join(rows)}
      </div>
      <script>
        (function () {{
          window.__timelines["captions"] = gsap.timeline({{ paused: true }});
        }})();
      </script>
    </template>
  </body>
</html>
"""
os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
open(os.path.join(ROOT, "compositions/captions.html"), "w").write(out)


def ts(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


srt = "\n".join(f"{i + 1}\n{ts(st)} --> {ts(en)}\n{tx}\n" for i, (st, en, tx) in enumerate(caps))
open(os.path.join(ROOT, "captions.srt"), "w").write(srt)
print(len(caps), "captions -> compositions/captions.html, captions.srt")
for st, en, tx in caps:
    if len(tx.split()) > MAX + 1 or en - st < 1.2:
        print(f"  check {st:.2f} ({en - st:.2f}s): {tx}")
