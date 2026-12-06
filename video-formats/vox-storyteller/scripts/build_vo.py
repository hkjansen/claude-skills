"""Build the voice-over from SCRIPT.md: one Kokoro take per sentence, edge silence trimmed, joined with fixed pauses.

  ~/.cache/hf-kokoro/.venv/bin/python <skill>/scripts/build_vo.py <project> [--voice bm_george --speed 0.93 --lang en-gb]

SCRIPT.md format: each chapter is "## cNN — Title" followed by its text; the script ends at a line "---".
  " / " marks a beat (a visual change); beats get estimated start times.
  {shown|spoken} shows one thing on screen and says another, e.g. {£304 million|three hundred and four million pounds}
  or {Isak|Ee-sack}. Captions use the shown text, Kokoro reads the spoken text.

Writes <project>/assets/audio/vo.mp3 and vo-timing.json:
  {"duration", "voice", "chapters": [{"id", "title", "start", "end", "sentences": [{"text", "spoken", "start", "end",
   "phrases": [{"text", "start"}]}]}]}
All times are seconds on the film's timeline. Run build_captions.py and scaffold.py afterwards.
"""
import argparse, json, os, re, subprocess
import numpy as np, soundfile as sf, kokoro_onnx

M = os.path.expanduser("~/.cache/hyperframes/tts")
SR = 24000

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--voice", default="bm_george")
ap.add_argument("--speed", type=float, default=0.93)
ap.add_argument("--lang", default="en-gb")
ap.add_argument("--lead", type=float, default=0.6, help="silence before the first word")
ap.add_argument("--sentence-gap", type=float, default=0.42)
ap.add_argument("--chapter-gap", type=float, default=2.2, help="breath between chapters (the camera moves here)")
ap.add_argument("--title-gap", type=float, default=1.6, help="gap before c02 when c02 is a short title card")
ap.add_argument("--tail", type=float, default=3.5, help="silence after the last word")
a = ap.parse_args()

ROOT = os.path.abspath(a.project)
src = open(os.path.join(ROOT, "SCRIPT.md")).read()
chapters = re.findall(r"^## (c\d\d) — (.*?)\n(.*?)(?=\n## |\n---|\Z)", src, re.S | re.M)
assert chapters, "no '## cNN — Title' chapters found in SCRIPT.md"
model = kokoro_onnx.Kokoro(f"{M}/models/kokoro-v1.0.onnx", f"{M}/voices/voices-v1.0.bin")

MARK = re.compile(r"\{([^{}|]*)\|([^{}]*)\}")
shown = lambda s: MARK.sub(lambda m: m.group(1), s)
spoken = lambda s: MARK.sub(lambda m: m.group(2), s)


def trim(x, thr=0.008):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx):
        return x
    return x[max(idx[0] - int(0.02 * SR), 0):min(idx[-1] + int(0.06 * SR), len(x))]


def gap(sec):
    return np.zeros(int(sec * SR), dtype=np.float32)


out, timing, t = [gap(a.lead)], [], a.lead
for ci, (cid, title, body) in enumerate(chapters):
    if ci > 0:
        g = a.title_gap if cid == "c02" else a.chapter_gap
        out.append(gap(g)); t += g
    body = " ".join(body.split())
    # a sentence ends at . ? or ! (optionally closed by a quote) followed by a space; braces are kept whole
    sentences = re.findall(r'(?:\{[^{}]*\}|[^{}])+?[.?!]["”’]?(?=\s|$)', body)
    ch = {"id": cid, "title": title.strip(), "start": round(t, 3), "sentences": []}
    for si, s in enumerate(sentences):
        if si > 0:
            out.append(gap(a.sentence_gap)); t += a.sentence_gap
        phrases = [p.strip() for p in re.split(r"(?:^|\s)/(?:\s|$)", s) if p.strip()]
        say = " ".join(spoken(p) for p in phrases)
        samples, rate = model.create(say, voice=a.voice, speed=a.speed, lang=a.lang)
        assert rate == SR
        x = trim(np.asarray(samples, dtype=np.float32))
        dur = len(x) / SR
        # phrase starts estimated by each phrase's share of the spoken characters
        total = sum(len(spoken(p)) for p in phrases) + len(phrases) - 1
        acc, ph = 0, []
        for p in phrases:
            ph.append({"text": shown(p), "start": round(t + dur * acc / total, 3)})
            acc += len(spoken(p)) + 1
        ch["sentences"].append({"text": " ".join(shown(p) for p in phrases), "spoken": say,
                                "start": round(t, 3), "end": round(t + dur, 3), "phrases": ph})
        out.append(x); t += dur
        print(f"{cid} {si:2d} {dur:5.2f}s  {say[:70]}")
    ch["end"] = round(t, 3)
    timing.append(ch)
out.append(gap(a.tail)); t += a.tail

audio = np.concatenate(out)
peak = float(np.max(np.abs(audio)))
if peak > 0.89:
    audio = audio / peak * 0.89
wav = os.path.join(ROOT, "assets/audio/vo.wav")
os.makedirs(os.path.dirname(wav), exist_ok=True)
sf.write(wav, audio, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-ar", "44100", "-b:a", "160k",
                os.path.join(ROOT, "assets/audio/vo.mp3")], check=True)
os.remove(wav)
json.dump({"duration": round(t, 3), "voice": {"id": a.voice, "speed": a.speed, "lang": a.lang}, "chapters": timing},
          open(os.path.join(ROOT, "assets/audio/vo-timing.json"), "w"), indent=1, ensure_ascii=False)

words = sum(len(s["spoken"].split()) for c in timing for s in c["sentences"])
print(f"\nTOTAL {t:.1f}s ({int(t // 60)}:{t % 60:04.1f}), {words} words, {words / (t / 60):.0f} wpm overall")
for c in timing:
    print(f"  {c['id']} {c['start']:7.2f}–{c['end']:7.2f}  {c['title']}")
