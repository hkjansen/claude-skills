"""Master the audio of a rendered film for YouTube: −14 LUFS integrated, true peak safely below −1 dBFS.

  python3 master_audio.py renders/<slug>-raw.mp4 "<Video> - final.mp4"

Two-pass loudnorm in dynamic mode (I −14, TP −1.5, LRA 11), then alimiter (limit 0.75, run at 192 kHz
so it catches inter-sample peaks), resampled to 48 kHz AAC 192k. The video stream is copied.
Why the limiter: on the GrokBot mix loudnorm alone left the true peak at +3.1 dBFS, and
linear=true clipped the Claude Duet mix. The script re-measures the result and exits 1 if the true
peak is above −1 dBFS or the loudness is off by more than 1 LU.
"""
import json, re, subprocess, sys

I, TP, LRA = -14.0, -1.5, 11.0


def measure(f, extra=""):
    af = f"{extra + ',' if extra else ''}loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json"
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af", af, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return json.loads(re.findall(r"\{[^{}]+\}", err)[-1])


def main():
    src, dst = sys.argv[1], sys.argv[2]
    m = measure(src)
    print(f"in : {m['input_i']} LUFS, TP {m['input_tp']} dBFS")
    af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=false,"
          "aresample=192000,alimiter=limit=0.75:level=false,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v", "-map", "0:a", "-c:v", "copy",
                    "-af", af, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst], check=True)
    r = measure(dst)
    i, tp = float(r["input_i"]), float(r["input_tp"])
    print(f"out: {i} LUFS, TP {tp} dBFS -> {dst}")
    if tp > -1.0 or abs(i - I) > 1.0:
        print("OUT OF SPEC: re-check the mix (music bed levels, SFX peaks) before delivering")
        sys.exit(1)


if __name__ == "__main__":
    main()
