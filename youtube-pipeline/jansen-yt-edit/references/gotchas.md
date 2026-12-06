# Gotchas from past edits

## Screenshots and logos (`scripts/capture.py`, headless Chrome over CDP)
- YouTube embeds fail headless (Error 153): capture YouTube search-result cards instead.
- Sites with smooth scroll (claude.com): measure highlight boxes after an instant scroll (capture.py
  forces `scrollBehavior = auto`).
- Cloudflare / CAPTCHA pages (AP, The Witness, openai.com/codex, grok.com): read them in the in-app
  browser and typeset the headline, or use another official page (xAI mark from docs.x.ai).
- Cookie banners are hidden from the picture, never accepted or declined.
- Logos: crop from 4× screenshots of the official page or app icon (`/Applications/<App>.app`);
  handle icons from simple-icons.

## Images
- Codex image generation: at most 9 per session. Batch (one 2×2 or 3×3 sheet, then crop).
  `codex exec` hangs in the background waiting on stdin, and `-i` is variadic and swallows the
  prompt: always feed the prompt with `- < prompt.txt`.
- Codex maps of Hong Kong aren't geographically right: use real Google Maps
  (`maps.google.com/maps?ll=..&z=..&hl=zh-TW&output=embed` in a local iframe page, captured with a
  real 15 s wait; `--virtual-time-budget` gives blank tiles).
- `hyperframes remove-background` keeps only people; phones, laptops and cups go in as photo cards.
- Any CC BY photo: credit on screen and in the description.

## Footage
- Re-encode every clip with `-g 30` (GOP = fps) so Studio and render seek frame-exactly.
- Check supplied clips aren't truncated (ffprobe duration vs. what Jansen says); GrokBot's first-cut
  files arrived cut short and had to be re-copied.
- Cut inserts on real pauses (`snap_cuts.py`); SRT end times run ~0.3 s early.
- A cue that straddles an insert keeps only its longer side.

## Build hygiene
- Scene sources (`tools/scenes/*.html` or the build script) are the source of truth; `compositions/`
  is generated. One-off generator scripts (make_scenes*.py, build_sf.py) must not be re-run after
  hand edits; note that in the EDIT_BRIEF.
- Never let a build step write the signed-off SRT (Claude Duet: a build once overwrote Jansen's
  hand-edited SRT; restored from backup).
- Re-run font subsetting after any text change, or new characters render as tofu.

## Audio
- loudnorm `linear=true` clipped the Claude Duet mix; loudnorm alone overshot to TP +3.1 on GrokBot.
  `master_audio.py` (dynamic + alimiter) handles both.
- HyperFrames render output can come out at about −20 LUFS; always master, never deliver the raw render.
