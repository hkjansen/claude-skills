"""Prepare Jansen's talking-head recording for a HyperFrames edit.

  python3 prep_source.py --project hf-<slug> --src "<Video>.mp4" [--srt "<Video> - clean.srt"]
        [--speed 1.2] [--cut 422.38-423.20 --cut 558.07-596.06 ...] [--trim-pauses]

  - removes each --cut (raw seconds; both ends snapped to the quietest 10 ms within ±0.35 s)
  - --trim-pauses shortens every pause > 0.7 s to 0.25 s (off by default: Jansen chose "no filler
    trimming" for GrokBot; Claude Duet used it). Ask which he wants.
  - speeds up by --speed with pitch kept (his talk runs at 1.2×; test clips stay 1.0×, don't pass them here)
  -> <project>/assets/footage/main.mp4   (muted picture source, GOP = fps so seeking is exact)
     <project>/assets/audio/voice.m4a    (voice track, the audio the film plays)
     <project>/assets/data/keep.json     (what edl.py reads)
     <srt minus extension> - cut.srt     (working captions on the main.mp4 timeline, if --srt)
"""
import argparse, array, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl import EDL, parse_srt, write_srt  # noqa: E402

SR, MAX_PAUSE, KEEP_PAUSE, NOISE = 16000, 0.7, 0.25, "-38dB"


def duration(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def pcm(f):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"])
    a = array.array("h"); a.frombytes(raw)
    return a


def quietest(samples, t, reach=0.35):
    win = SR // 100
    best, best_t = None, t
    for k in range(int((t - reach) * 100), int((t + reach) * 100) + 1):
        i = k * win
        if i < 0 or i + win > len(samples):
            continue
        e = sum(abs(x) for x in samples[i:i + win])
        if best is None or e < best:
            best, best_t = e, (k + 0.5) / 100
    return best_t


def silences(f):
    out = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", f"silencedetect=noise={NOISE}:d={MAX_PAUSE}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    e = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    return list(zip(s, e + [None] * (len(s) - len(e))))


def subtract(keep, a, b):
    out = []
    for x, y in keep:
        if b <= x or a >= y:
            out.append((x, y)); continue
        if a > x:
            out.append((x, a))
        if b < y:
            out.append((b, y))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--srt")
    ap.add_argument("--speed", type=float, default=1.2)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--cut", action="append", default=[], help="raw a-b seconds")
    ap.add_argument("--trim-pauses", action="store_true")
    o = ap.parse_args()
    root, fps = os.path.abspath(o.project), o.fps
    for d in ("footage", "audio", "data"):
        os.makedirs(os.path.join(root, "assets", d), exist_ok=True)

    dur = duration(o.src)
    keep, snapped = [(0.0, dur)], []
    samples = pcm(o.src) if o.cut else None
    for c in o.cut:
        a, b = (float(x) for x in c.split("-"))
        a2, b2 = quietest(samples, a), quietest(samples, b)
        snapped.append((round(a2, 3), round(b2, 3)))
        keep = subtract(keep, a2, b2)
    pauses = 0
    if o.trim_pauses:
        for s, e in silences(o.src):
            e = dur if e is None else e
            if e - s > MAX_PAUSE:
                keep = subtract(keep, 0.0 if s < 0.05 else s + KEEP_PAUSE / 2, e - KEEP_PAUSE / 2)
                pauses += 1
    snap = lambda t: round(t * fps) / fps
    keep = [(snap(a), snap(b)) for a, b in keep if snap(b) - snap(a) >= 2 / fps]

    parts, labels = [], []
    for i, (a, b) in enumerate(keep):
        parts.append(f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[v{i}]")
        parts.append(f"[0:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,"
                     f"afade=t=out:st={max(0, b - a - 0.006):.4f}:d=0.006[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    fc = (";".join(parts) + ";" + "".join(labels) + f"concat=n={len(keep)}:v=1:a=1[vc][ac];"
          f"[vc]setpts=PTS/{o.speed},fps={fps}[v];[ac]atempo={o.speed}[a]")
    fcf = os.path.join(root, "assets", "data", "cut_filter.txt")
    open(fcf, "w").write(fc)
    main_mp4 = os.path.join(root, "assets", "footage", "main.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", o.src, "-filter_complex_script", fcf, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", str(fps), "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", main_mp4], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", main_mp4, "-vn", "-c:a", "copy",
                    os.path.join(root, "assets", "audio", "voice.m4a")], check=True)
    json.dump({"source": os.path.basename(o.src), "duration": dur, "speed": o.speed, "cuts": snapped, "keep": keep},
              open(os.path.join(root, "assets", "data", "keep.json"), "w"), indent=1)

    if o.srt:
        edl = EDL(root, inserts=[])
        cues = [(a2, b2, t) for a, b, t in parse_srt(o.srt) for a2, b2 in [edl.span(a, b)] if b2 - a2 >= 0.2]
        out = re.sub(r"(\.srt)?$", "", o.srt, count=1)
        out = re.sub(r" - clean$", "", out) + " - cut.srt"
        write_srt(out, cues)
        print("working captions ->", out)
    kept = sum(b - a for a, b in keep)
    print(f"{dur:.2f}s raw -> {kept:.2f}s kept ({len(keep)} pieces, {pauses} pauses shortened) -> {kept / o.speed:.2f}s at {o.speed}x")
    if snapped:
        print("cuts snapped:", snapped)


if __name__ == "__main__":
    main()
