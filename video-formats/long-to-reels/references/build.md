# Build, render, deliver (Stage 2, after plan approval)

Read the `hyperframes` skill (and its `references/types/vertical.md` and `captions.md`) before
building. This file covers only what is specific to these clips.

## Project layout

```
<video folder>/
  CLIP_PLAN.md            approved plan + 決定紀錄
  hf-reels-<slug>/
    clip-01-b/            one HyperFrames project per clip (npx hyperframes init)
    clip-02-a/
    ...
    renders/              raw and mastered MP4s
  CAPTIONS.md             IG caption per clip, ready to paste
```

Per clip: cut the source ranges from the plan, snapping every in/out point to a real pause with
`python3 ~/.claude/skills/jansen-yt-edit/scripts/snap_cuts.py "<recording>" <raw seconds…>`
(SRT times run ~0.3 s early). B clips cut hard between stretches; A clips trim within one stretch.

## Canvas and framing

- 1080×1920, 30 fps. Everything readable stays inside the shared safe zone (y 288–1248, x 120–888,
  narrowing to 780 px wide below y 840); `npx hyperframes check` flags `outside_safe_zone`.
- **Talking head from a 16:9 recording**: crop to the face full-bleed. A 1080p source cropped to
  9:16 is upscaled about 1.8×; if it looks soft, punch in less and fill with B-roll, or use the
  letterbox layout (16:9 band in the middle, title above, captions below). Letterbox read as the
  lowest-production look in the DOAC study, so prefer full-bleed when the source allows.
- **Two speakers**: in the opening, stack host (top half) and guest (bottom half); afterwards cut
  between full-bleed singles.
- Punch-ins (1.0 → 1.15) on emphasis count as cuts for pacing; so do B-roll, graphics and
  screenshots (`jansen-yt-edit/scripts/capture.py` for web pages).

## Brand elements (Jansen's channel)

| Element | Spec |
|---|---|
| Fonts | Noto Sans TC subset per project (`jansen-yt-edit/scripts/build_fonts.py` after every text change); Inter for Latin |
| Title card A | White rounded box (radius ~28 px, padding 28/40), ink `#2A2224` text, weight 900, ~72 px, ≤ 2 lines, centred around y 760 |
| Title card B | Ink `#2A2224` box, cream `#F7EBC3` text, one keyword in pastel orange `#F4B183`, same size and place |
| Credential tag | White 30–34 px text with a small hand-drawn arrow toward the speaker, appears 0.5 s, gone by 3 s |
| Captions | 書面語, word-by-word or short phrases, white with a dark stroke/shadow, ~64 px, weight 800, bottom of the safe zone; emphasis words in `#F4B183` or larger. Wrap with `srt_tools.wrap` so no 詞語 splits. Host captions `#FFD54A` when there are two speakers. |
| Handle chip | 「@janstechblog」 small, top of the safe zone, cream on ink; whole clip |
| B end card | Last ~4 s: 「看完整集」 + YouTube icon (`jansen-yt-edit/assets/icons/si-youtube.svg`) + 「@JansenLu」, centred low in the safe zone, over the final question |
| Music | Optional bed at 0.06–0.10 under speech; Jansen prefers R&B/jazz, not hip-hop (`jansen-yt-edit/assets/music/`). SFX sparingly: whoosh on topic jumps in B, pop on the end card. |

Motion: title card in at frame 0 (no fade-in, it must be readable on the thumbnail frame), out with
a 0.2 s fade as captions start. Hard cuts between B stretches; no transitions.

## Check, Studio gate, render

1. `npx hyperframes check` in each clip project: 0 lint errors, no safe-zone warnings on text.
2. Open Studio (`npx hyperframes preview --background`) and tell Jansen what to look at per clip:
   the first 3 s (title card + first word), the payoff moment, the ending/cut and end card. Log his
   notes in 決定紀錄. Render only after his go.
3. Preflight disk: `python3 ~/.claude/skills/jansen-yt-edit/scripts/preflight.py <clip project> --minutes 2`.
   Trash only what he approves.
4. Render: `npx hyperframes render --crf 18 -o ../renders/clip-01-b-raw.mp4` (background, with a
   progress watchdog).
5. Master: `python3 ~/.claude/skills/jansen-yt-edit/scripts/master_audio.py renders/clip-01-b-raw.mp4 "renders/<Episode> - clip 01 B.mp4"`
   (−14 LUFS, TP ≈ −2).
6. Verify: `python3 ~/.claude/skills/long-to-reels/scripts/pace_check.py "renders/<file>.mp4" --template B`
   for every clip, plus ffprobe for 1080×1920, 30 fps, audio present. Spot-check frame 0 (it is the
   thumbnail), the payoff and the last frame.

## Deliver

- Mastered MP4 per clip.
- `CAPTIONS.md`: per clip, the final IG caption in the template's CTA pattern, the keyword, and
  hashtags only if Jansen uses them.
- Posting order: all clips of the episode the same day; B and its sibling A clips together.
- Reply with links to every file and the folder, and any pace_check misses.
