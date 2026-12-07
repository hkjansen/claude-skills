#!/usr/bin/env python3
"""Check a rendered clip's length and cut density against its template.

  python3 pace_check.py "<clip>.mp4" --template A|B [--threshold 0.12]

Counts visual changes with ffmpeg scene detection (graphics transitions and large caption changes
count too, as they did in the DOAC study the templates come from), then reports:
  duration, first cut time, cuts in the first 10 s, cuts per 10 s in the middle (excluding the
  first and last 10 s), cuts in the last 10 s, and whether each matches the template.
Length outside the usual range prints WARN; pacing that crosses into the other template prints MISS.
Exit code 0 = no MISS, 1 = a MISS.
"""
import argparse, re, subprocess, sys

SPEC = {
    # length: soft range from the DOAC sample (a miss is only a warning, length was a tendency)
    # mid: middle cuts per 10 s; the A/B boundary sits between A's max (4.7) and B's min (6.3),
    # so only crossing 5.5 into the other template's territory counts as a miss
    "A": {"length": (35, 105), "mid_max": 5.5},
    "B": {"length": (90, 125), "mid_min": 5.5},
}


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"ffprobe failed: {out.stderr.strip()}")
    return float(out.stdout.strip())


def cut_times(path, threshold):
    cmd = ["ffmpeg", "-hide_banner", "-i", path, "-vf",
           f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    return [float(t) for t in re.findall(r"pts_time:([0-9.]+)", out.stderr)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--template", required=True, choices=["A", "B"])
    ap.add_argument("--threshold", type=float, default=0.12)
    a = ap.parse_args()

    d = duration(a.clip)
    cuts = cut_times(a.clip, a.threshold)
    first = next((t for t in cuts if t > 0.2), None)
    head = sum(1 for t in cuts if t < 10)
    tail = sum(1 for t in cuts if t > d - 10)
    mid_span = max(d - 20, 1)
    mid = sum(1 for t in cuts if 10 <= t <= d - 10) / (mid_span / 10)

    spec = SPEC[a.template]
    misses = 0

    print(a.clip)
    lo, hi = spec["length"]
    lstat = "ok" if lo <= d <= hi else "WARN"
    print(f"{'duration (s)':<26}{d:.1f}  {lstat} (template {a.template} usual range {lo}–{hi})")
    print(f"{'first cut (s)':<26}{first if first is not None else 'none'}")
    print(f"{'cuts in first 10 s':<26}{head}")
    if a.template == "A":
        ok = mid <= spec["mid_max"]
        rule = f"A stays at or below {spec['mid_max']}"
    else:
        ok = mid >= spec["mid_min"]
        rule = f"B needs at least {spec['mid_min']}"
    misses += not ok
    print(f"{'middle cuts per 10 s':<26}{mid:.1f}  {'ok' if ok else 'MISS'} ({rule})")
    print(f"{'cuts in last 10 s':<26}{tail}")
    if not ok and a.template == "A":
        print("note: pacing reads like a B clip; check the clip really has one topic")
    if not ok and a.template == "B":
        print("note: B clips need more visual change: B-roll, graphics, punch-ins between topics")
    sys.exit(1 if misses else 0)


if __name__ == "__main__":
    main()
