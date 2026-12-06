# Render and master

Only after Jansen says go, having approved the full cut in Studio.

## 1. Preflight
`python3 <skill>/scripts/preflight.py <hf-project> --minutes <runtime>`
- Free space vs. need (frame cache ≈ 0.2 GB per output minute + output + 2 GB headroom).
- Lists obsolete files that could free space, largest first, with reasons:
  Studio history in `~/.cache/hyperframes/history` for delivered or deleted projects, raw/nocaps/old
  teaser renders inside delivered projects, `.chrome-profile/` folders, supplied `*-full.mp4`
  originals already re-encoded, idle Whisper models, and what `npx hyperframes clean --dry-run`
  would reclaim (extracted-frame cache, history blobs).
- Show the list to Jansen with sizes. Move to the Trash only what he approves (Finder Trash, not rm);
  `npx hyperframes clean` only after his OK. Never delete a project's `.hyperframes/` folder wholesale.
- Do this even when space looks sufficient. The Mac has run at 96–98% full, and a render that dies
  at minute 30 costs more than the check.

## 2. Final checks
- `npx hyperframes check` passes (lint 0 errors; caption hold-time warnings are expected).
- Caption source is the signed-off SRT; `srt_tools.py check` is clean on the final SRT.
- Image credits present on screen where the licence asks (CC BY).
- Fonts re-subset after the last text change.

## 3. Render
- `npx hyperframes render --crf 18 -o renders/<slug>-raw.mp4` in the background, with a watchdog on
  progress; expect ~2 min of render per minute of film (16:27 took 31 min, 18:19 took 39 min).
- Long films on a tight disk: render in chunks and concat.
- For a teaser, also render a caption-free version (`NOCAPS=1` build) so captions can be re-set large.

## 4. Master audio
`python3 <skill>/scripts/master_audio.py renders/<slug>-raw.mp4 "<Video> - final.mp4"`
Two-pass loudnorm (dynamic, I −14, TP −1.5) + alimiter at 192 kHz → about −14.3 LUFS, TP ≈ −2 dBFS.
Video stream copied. The script exits 1 if the result is out of spec.

## 5. Verify
- ffprobe: duration, 1920×1080, 30 fps, audio present.
- Spot-check frames at the intro, each subscribe pill and the outro.
