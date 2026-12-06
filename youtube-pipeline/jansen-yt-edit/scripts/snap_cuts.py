"""Snap insert/cut points to real pauses in Jansen's voice (SRT end times run ~0.3 s early).

  python3 snap_cuts.py "<Video>.mp4" 174.62 332.45 509.40 ...      (raw seconds)

For each time, looks ±1.5 s for silences ≥ 0.15 s (silencedetect -35 dB) and prints the pause that
contains or follows the time: where the speech stops and where it restarts. Put an insert at the
speech-stop point (+0.05 s), never on the SRT time itself. If no pause is found, the line is printed
with "no pause": pick the point by ear in Studio.
"""
import re, subprocess, sys


def pauses(src, a, b, noise="-35dB", d=0.15):
    out = subprocess.run(["ffmpeg", "-nostats", "-ss", f"{max(0, a):.3f}", "-t", f"{b - a:.3f}", "-i", src, "-vn",
                          "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = [float(x) + max(0, a) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    e = [float(x) + max(0, a) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    return list(zip(s, e + [b] * (len(s) - len(e))))


def main():
    src, times = sys.argv[1], [float(x) for x in sys.argv[2:]]
    for t in times:
        ps = pauses(src, t - 1.5, t + 1.5)
        hit = [p for p in ps if p[1] >= t - 0.1]
        if not hit:
            print(f"{t:9.2f}  no pause within ±1.5 s")
            continue
        s, e = min(hit, key=lambda p: abs(p[0] - t) if p[0] > t else 0)
        print(f"{t:9.2f}  speech stops {s:9.2f}  restarts {e:9.2f}  (pause {e - s:.2f} s)  -> cut at {s + 0.05:.2f}")


if __name__ == "__main__":
    main()
