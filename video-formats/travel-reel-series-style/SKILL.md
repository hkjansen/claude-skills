---
name: travel-reel-series-style
description: Reusable visual and editing system for creating calm 9:16 travel reels and vertical shorts in a consistent series style. Use when the user asks to apply this style to a travel reel, Instagram Reel, vertical trip video, hidden-place edit, accessible destination reel, safe-zone captions, large centered location opener, relaxed minimal captions, or an ending info card with rating/transport/advice rows.
---

# Travel Reel Series Style

## Overview

Create calm, readable 9:16 travel reels with a consistent series identity. Preserve a relaxed “worth saving” travel feeling: natural footage, slow pacing, minimal text, safe-zone placement, and a signature opener/ending card.

Use the bundled logo at `assets/series-logo.png` only when the user wants this specific series mark. If the next reel has a different logo or destination series, use the user-provided logo instead.

## Production Workflow

1. Inspect every source image/video before editing. List unused assets and either include them or explain why they do not fit.
2. Build a 25-30 second reel when enough footage exists. Prefer using more of each original clip over artificial slow motion.
3. Use a strong hero photo or calm hero shot as the opener with a 2-3 second zoom-in.
4. Place text inside the provided IG Reels safe zone if a safe-zone image is available in the project.
5. Animate on-screen text with subtle fade/slide. Avoid hard pops.
6. Render and extract proof frames for opener, at least one caption, and final info card. Iterate if text covers faces or is too small.

## Visual System

- Canvas: `1080x1920`, 30fps, H.264, AAC audio.
- Mood: chill, natural, sunlit or atmospheric, accessible, save-worthy.
- Palette: deep translucent overlay, light readable text, one warm accent color.
- Typography: bold Traditional Chinese sans-serif for Chinese reels; keep captions large enough to read on a phone.
- Motion: slow zooms, 0.35-0.5s crossfades, soft caption fade/slide.
- Avoid: dense paragraphs, tiny captions, busy sticker clutter, text over faces, fast cuts under 2 seconds.

## Opener

Use the opener as the series signature:

- Background: the strongest personal/place photo, ideally with the traveler or destination clearly visible.
- Motion: gentle zoom-in for 2-3 seconds.
- Overlay: dim rectangular box centered or lower-centered. Move it down if it covers a face.
- Logo: place the relevant series logo large, about 4-8x a small badge size. It can be partially oversized inside the box, but faces must stay visible.
- Text: include a short series label and the location name. Location name should be the largest text.

For face safety, title cards should sit around torso, foreground, sky, water, wall, or other low-detail areas rather than across eyes or facial features.

## Captions

Keep captions sparse and readable. Use one thought at a time.

Suggested caption pattern:

- Tag pill in the accent color: category, e.g. `交通`, `秘境感`, `消暑`, `親子`, `散步`, `收藏`
- Main text in a dark translucent strip: one short sentence
- Duration: 3-4 seconds per caption
- Animation: fade in plus slide from left by about 28-40px; fade out before the next transition

Caption writing principles:

- Say what makes the place easy, memorable, seasonal, scenic, or worth saving.
- Prefer concrete access facts, sensory details, and simple recommendations.
- Avoid long explanations that require pausing the reel.

## Ending Info Card

End with a collectible info card over a calm background photo/video. Use a logo or series mark above a save cue such as `收藏`, then a white translucent card with concise rows.

Typical rows:

- `建議`
- `適合`
- `交通`
- `推薦`
- `易去`

Adapt row labels to the destination. Use stars as `★★★★☆` for 4/5 when ratings are requested. Keep transport text compact and legible. The info card should stay on screen about 3.5-4.5 seconds.

## Reference Details

Read `references/layout-and-timing.md` when implementing or tuning the edit. It contains practical layout, timing, animation, and QA checks for this reusable travel reel style.
