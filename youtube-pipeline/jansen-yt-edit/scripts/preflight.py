"""Disk preflight before a HyperFrames render. Lists, never deletes.

  python3 preflight.py <hf-project-dir> [--minutes 18]

1. Free space vs. what the render needs (frame cache ≈ 0.2 GB per output minute + the MP4 + 2 GB headroom;
   an 18-min film needed ~3 GB of cache plus ~1 GB of output).
2. Obsolete files that could free space, largest first, each with the reason it looks obsolete:
   - ~/.cache/hyperframes/history/<id>: Studio history of projects whose folder is gone, or that already
     have a delivered "* - final.mp4" next to them (losing it only drops undo history in Studio)
   - renders/*.mp4 inside finished projects (raw / nocaps / older teaser versions) when a final exists
   - .chrome-profile/ folders left by capture.py (recreated on the next capture)
   - leftover source copies: "*-full.mp4" originals already re-encoded into assets/clips/,
     truncated files the brief says to ignore (check the EDIT_BRIEF before trusting these)
   - Whisper models in ~/.cache/hyperframes/whisper not used for 30+ days
   - what `npx hyperframes clean --dry-run` reports for this project
Show the list with sizes to Jansen and move to the Trash only what he OKs (never rm; never delete a
project's .hyperframes/ folder wholesale, it holds the project's history).
"""
import argparse, glob, json, os, shutil, subprocess, time

HOME = os.path.expanduser("~")
CHANNEL = os.path.join(HOME, "Documents/Cowork/01_Active Projects/Jansen YT Channel")


def size(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    t = 0
    for dp, _, fs in os.walk(p):
        for f in fs:
            try:
                t += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return t


def gb(n):
    return f"{n / 1e9:5.2f} GB"


def finished(proj):
    """A project counts as delivered when its parent folder holds a '* - final.mp4' or the project has a teaser render."""
    parent = os.path.dirname(proj.rstrip("/"))
    return bool(glob.glob(os.path.join(parent, "* - final.mp4")))


def history_entries():
    out = []
    for d in glob.glob(os.path.join(HOME, ".cache/hyperframes/history/*")):
        proj = None
        try:
            pj = json.load(open(os.path.join(d, "project.json")))
            proj = pj.get("projectDir") or pj.get("root") or pj.get("dir") or pj.get("path")
        except Exception:
            pass
        if not proj:
            try:
                txt = open(os.path.join(d, "project.json"), errors="ignore").read()
                i = txt.find("/Users/")
                proj = txt[i:txt.find('"', i)] if i >= 0 else None
            except Exception:
                pass
        out.append((d, proj))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--minutes", type=float, default=None)
    o = ap.parse_args()
    proj = os.path.abspath(o.project)

    free = shutil.disk_usage(HOME).free
    mins = o.minutes
    if mins is None:
        try:
            meta = json.load(open(os.path.join(proj, "assets", "data", "edl.json")))
            mins = meta.get("total", 0) / 60
        except Exception:
            mins = 20
    need = mins * 0.2e9 + mins * 0.06e9 + 2e9
    print(f"free {gb(free)}   needed for a {mins:.1f}-min render ≈ {gb(need)}   -> {'OK' if free > need else 'NOT ENOUGH'}\n")

    cands = []
    for d, p in history_entries():
        if p and os.path.abspath(p) == proj:
            continue
        if not p or not os.path.isdir(p):
            cands.append((size(d), d, f"Studio history; project folder gone ({p or 'unknown'})"))
        elif finished(p):
            cands.append((size(d), d, f"Studio history of a delivered project ({os.path.relpath(p, HOME)})"))
    for r in glob.glob(os.path.join(CHANNEL, "**", "renders", "*.mp4"), recursive=True):
        p = os.path.dirname(os.path.dirname(r))
        if os.path.abspath(p) != proj and finished(p):
            cands.append((size(r), r, "render inside a delivered project (the final/teaser MP4 sits in the parent folder)"))
    for c in glob.glob(os.path.join(CHANNEL, "**", ".chrome-profile"), recursive=True):
        cands.append((size(c), c, "capture.py browser profile (recreated on next capture)"))
    for f in glob.glob(os.path.join(CHANNEL, "**", "*-full.mp4"), recursive=True):
        cands.append((size(f), f, "original supplied clip; check it was re-encoded into assets/clips/ first"))
    now = time.time()
    for m in glob.glob(os.path.join(HOME, ".cache/hyperframes/whisper/models/*")):
        idle = (now - os.stat(m).st_atime) / 86400
        if idle > 30:
            cands.append((size(m), m, f"Whisper model unused for {idle:.0f} days (re-downloads on demand)"))

    cands = [c for c in cands if c[0] > 20e6]
    cands.sort(reverse=True)
    total = sum(c[0] for c in cands)
    print(f"Obsolete candidates ({gb(total)} in total) — show Jansen, Trash only what he OKs:")
    for n, p, why in cands:
        print(f"  {gb(n)}  {p.replace(HOME, '~')}\n           {why}")

    print("\nnpx hyperframes clean --dry-run:")
    try:
        r = subprocess.run(["npx", "--no-install", "hyperframes", "clean", "--dry-run"], cwd=proj,
                           capture_output=True, text=True, timeout=120)
        lines = (r.stdout.strip() or r.stderr.strip() or "nothing to clean").splitlines()
        big = [l for l in lines if "Would remove" in l or "Extracted video frames" in l or "Also reclaimable" in l]
        print("  " + "\n  ".join(big or lines[:8]))
        print("  (it removes only rebuildable copies; run `npx hyperframes clean` after Jansen OKs)")
    except Exception as e:
        print("  (could not run:", e, ")")


if __name__ == "__main__":
    main()
