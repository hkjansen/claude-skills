# Voice-over

## Default: Kokoro on this Mac (free, offline)
- Kokoro-82M (ONNX), the model `npx hyperframes tts` uses: `~/.cache/hyperframes/tts/models/kokoro-v1.0.onnx`
  + `voices/voices-v1.0.bin`. Python venv with kokoro-onnx at `~/.cache/hf-kokoro/.venv`
  (`scripts/setup_kokoro.sh` rebuilds both if missing).
- Voice `bm_george` (British male), speed 0.93, `en-gb`. Both films used it.
- `~/.cache/hf-kokoro/.venv/bin/python <skill>/scripts/build_vo.py <project>` (about 1–2 min for 8 min of VO).
  One take per sentence, edge silence trimmed, joined with 0.42 s between sentences, 2.2 s between chapters
  (1.6 s before the c02 title), 0.6 s lead, 3.5 s tail; peak normalised to 0.89. Flags change each.
- It writes `vo-timing.json`: every chapter, sentence and " / " beat with its start time on the film's
  timeline. Captions, panel seams and scene beats all read it, so picture and voice stay in sync without
  transcription. Beat starts inside a sentence are estimated by character share (±0.3 s); land a beat a
  little early rather than late.

## Pronunciation
You cannot hear the result. Before the Studio handoff:
- Respell names and foreign words likely to be mangled with `{Name|respelling}` (Isak → Ee-sack,
  Abramovich → Abra-moe-vitch, Heysel → High-zel). Test a doubtful one alone:
  `npx hyperframes tts "Heysel" -v bm_george -s 0.93 -o /tmp/t.wav`, then transcribe it back
  (`npx hyperframes transcribe /tmp/t.wav`) to see whether it comes out as the word.
- List the names you couldn't verify in the Studio handoff so Jansen listens for them.

## Other voices (only if he asks)
- Other Kokoro voices: `bf_emma`, `bf_isabella` (British female), `am_michael`, `am_adam` (American male),
  `af_heart`, `af_nova` (American female). `--voice am_michael --lang en-us`.
- A paid or cloned voice (MiniMax as in the 蔡天鳳 video, ElevenLabs, HeyGen via `/media-use`), or his own
  recording: produce one file per sentence named in order, or one file plus a transcript; then the timing
  must come from the audio (`npx hyperframes transcribe` word timings → rebuild `vo-timing.json` in the same
  shape). Ask him for the files or sign-in; never sign in for him.
- Chinese voice-over: Kokoro's Chinese voices are not good enough for the channel. Use MiniMax or his own
  recording; captions then follow the 書面語 rules (no Cantonese, scan the gate characters).

## Changing the voice later
Re-run `build_vo.py` with the new flags → `build_captions.py` → `scaffold.py` (updates panel windows and
seams) → re-time the beats in each chapter against the new beat comments (sentence lengths change).
