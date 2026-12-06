# Known pitfalls (all hit once; the template already handles the ones marked ✅)

## HyperFrames / rendering
- ✅ **Sub-composition root id is stripped.** The assembler moves `id="sN-root"` into `data-hf-authored-id`.
  wb.js looks the root up by either. Don't `getElementById` the root yourself.
- ✅ **Hidden scenes have no layout.** Scenes not on screen at load measure text as 0 px wide, so wb.js
  measures text in an off-screen span on `<body>`. Don't use `offsetWidth` of scene elements.
- ✅ **Stray dots.** Round line caps leave a dot where an undrawn dashed path starts. wb.js keeps each stroke
  at opacity 0 until its draw begins.
- ✅ **Captions under the hand.** `.cap` has `z-index: 100`. Keep it.
- **Preview cache.** Studio may serve an old copy of `assets/wb.js`. After editing it, reload the preview
  URL with a new query string (e.g. `?r=2`) before concluding a fix didn't work.
- **Snapshots** go to `snapshots/contact-sheet*.jpg` (split into -1/-2 when there are many frames).
- **Contrast check** fails orange text (#f0772b) on white. Text uses `--orange-text` (#cf5a12); keep that.
- Shared CSS/JS live in the index `<head>` (`<link>` / `<script src>`). Sub-composition `<head>` content is dropped.
- `check` warnings `timeline_track_too_dense` on captions.html are expected; errors are not.
- A full render of a 2–2.5 min 9:16 cut takes ~3–4 min on the M2. Run it in the background.

## Codex image generation
- `codex exec` waits on stdin when backgrounded. Always add `</dev/null`.
- `-i/--image` takes **multiple** files and swallows the prompt that follows it. Put `--image <file>` **after**
  the prompt string.
- Each image costs plan allowance. Generate only what can't be drawn in SVG (Jansen's reaction to "why 20 images?").
  The four Jansen poses ship with this skill; reuse them.
- Generated line art has a white background. Run `scripts/cutout.py` (characters `--sides t`, hand `--sides tl`,
  objects default) so interiors stay opaque and the board shows through outside.

## Logos
- `npx hyperframes media-use resolve --type logo --entity <brand> --intent "<Brand> logo" --project .`
  gives official SVGs for most brands. When it returns only a tiny favicon (.ico), fetch the SVG from
  Wikimedia Commons via the API (`action=query&prop=imageinfo&iiprop=url`) and ingest it with
  `resolve --from <file>`.

## Voice-over
- `npx hyperframes transcribe` returns sentence-level Cantonese with broken characters. Use
  `scripts/vo_tokens.py` (whisper.cpp large-v3, `-l yue -ml 1`) for token-level timings.
- Jansen speaks faster than the scripted pacing (≈ 25% shorter) and paraphrases (spoken Cantonese, re-ordered
  clauses). Captions keep the written wording; only their order/timing follows the voice.
- If he says two points in the opposite order to the script, swap the matching drawing blocks' cue indices
  in the scene (e.g. `C[0]` ↔ `C[1]`) so `anchors` stay increasing.
- Verify the mix: `ffmpeg -i video.mp4 -af silencedetect=noise=-40dB:d=0.6 -vn -f null -`. Silences should
  fall only at scene changes (and over a silent sources card).

## Content
- Jansen's own hook wording can overstate the research (e.g. "原來都是 AI 作的好事" when the source said the
  cause could not be determined). Flag it, explain the contradiction with a later scene, offer accurate options
  with the same punch.
- 「全國」 reads as China to a HK audience. Name the country (全美, 全英…).
- Cantonese scan before every delivery (CLAUDE.md list): 嘅 冇 俾 佢 哋 咁 喺 唔 睇 諗 咩 啲 嘢 呢個 呢啲.
