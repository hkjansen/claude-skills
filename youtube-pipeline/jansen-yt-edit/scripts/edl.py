# Maps raw recording seconds onto the output timeline of a HyperFrames edit.
#   from edl import EDL, parse_srt, write_srt
#   edl = EDL(project_root)            # reads assets/data/keep.json (+ assets/data/inserts.json if present)
#   edl.t(raw)  -> output seconds, inserted clips (channel intro, test clips …) included
#   edl.base(raw) -> seconds into assets/footage/main.mp4
# Author every timing in RAW seconds (what Jansen hears in the recording / the SRT) and convert with t().
# inserts.json: [[raw_time_it_goes_in_front_of, seconds, "name"], ...], e.g. [[174.94, 15.0, "intro"]]
import json, os, re


class EDL:
    def __init__(self, root, inserts=None):
        d = json.load(open(os.path.join(root, "assets", "data", "keep.json")))
        self.keep, self.speed = d["keep"], d["speed"]
        f = os.path.join(root, "assets", "data", "inserts.json")
        if inserts is None:
            inserts = json.load(open(f)) if os.path.exists(f) else []
        self.inserts = [(float(x[0]), float(x[1])) for x in inserts]

    def t(self, raw):
        """Output seconds for a raw time, including inserted clips."""
        return round(self.base(raw) + sum(d for r, d in self.inserts if raw >= r), 3)

    def base(self, raw):
        """Seconds into main.mp4 for a raw time; a time inside a removed stretch lands on the next kept frame."""
        acc = 0.0
        for a, b in self.keep:
            if raw < a:
                return round(acc / self.speed, 3)
            if raw <= b:
                return round((acc + raw - a) / self.speed, 3)
            acc += b - a
        return round(acc / self.speed, 3)

    def span(self, a, b):
        return self.t(a), self.t(b)

    @property
    def total(self):
        return round(sum(b - a for a, b in self.keep) / self.speed + sum(d for _, d in self.inserts), 3)


def _sec(x):
    h, m, r = x.strip().split(":")
    return int(h) * 3600 + int(m) * 60 + float(r.replace(",", "."))


def parse_srt(path):
    out = []
    for block in re.split(r"\n\s*\n", open(path, encoding="utf-8-sig").read().strip()):
        lines = block.split("\n")
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        a, b = lines[1].split("-->")
        out.append((_sec(a), _sec(b), " ".join(l.strip() for l in lines[2:])))
    return out


def _fmt(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(path, cues):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, text) in enumerate(cues, 1):
            f.write(f"{i}\n{_fmt(a)} --> {_fmt(b)}\n{text}\n\n")


def pick_subscribe_times(total, busy, start, targets=(300, 600, 900), dur=5.0, tail=20.0):
    """Subscribe pill slots: for each target (output seconds), the nearest half-second where a dur-long
    pill overlaps nothing in busy [(start, end)] (side panels, full-screen scenes, inserts).
    start = end of the cold open; nothing goes in the last `tail` seconds (outro)."""
    def free(t):
        return all(t + dur <= bs or t >= be for bs, be in busy)
    picks = []
    for target in targets:
        if target > total - tail:
            break
        cands = [t / 2 for t in range(int(start * 2), int((total - tail) * 2)) if free(t / 2)]
        if cands:
            picks.append(min(cands, key=lambda t: abs(t - target)))
    return picks
