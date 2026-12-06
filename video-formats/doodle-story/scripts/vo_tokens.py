# Token-level timings for Jansen's Cantonese voice-over, to fill tools/vo_timing.py.
#   python3 vo_tokens.py <project dir> [s0 s1 ...]      (default: every assets/vo/s*.m4a)
# Prints each clip's length, its leading silence and a token timeline like
#   |0.0 路透社|1.1透露,|2.0麥當…
# whisper.cpp splits multi-byte characters across tokens, so some glyphs show as "�" — read around them.
import glob, json, os, subprocess, sys

proj = sys.argv[1]
ids = sys.argv[2:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(proj, "assets/vo/s*.m4a")))
model = os.path.expanduser("~/.cache/hyperframes/whisper/models/ggml-large-v3.bin")
tdir = os.path.join(proj, "transcripts"); os.makedirs(tdir, exist_ok=True)
for sid in ids:
    m4a = os.path.join(proj, "assets/vo", f"{sid}.m4a"); wav = os.path.join(tdir, f"{sid}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", m4a, "-ar", "16000", "-ac", "1", wav], check=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", m4a]))
    base = os.path.join(tdir, f"c{sid[1:]}")
    subprocess.run(["whisper-cli", "-m", model, "-f", wav, "-l", "yue", "-ml", "1", "-ojf", "-of", base, "-np"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = json.loads(open(base + ".json", "rb").read().decode("utf-8", "replace"))
    toks = [(t["offsets"]["from"] / 1000, t["text"]) for seg in d["transcription"] for t in seg.get("tokens", []) if not t["text"].startswith("[_")]
    line = "".join(tx if k % 4 else f"|{t:.1f}{tx}" for k, (t, tx) in enumerate(toks))
    sil = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    import re
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", sil)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", sil)]
    lead = f"{ends[0]:.2f}" if starts and starts[0] < 0.05 and ends else "0"
    print(f"{sid}: vo={dur:.3f}s  speech starts ~{lead}s\n{line}\n")
