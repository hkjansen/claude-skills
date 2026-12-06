---
name: highlight-video-producer
description: >-
  Produce a highlight / 精華 video from a long live-stream recording (趙博Channel
  workflow). Use whenever the user gives a source video plus time-code ranges and
  a short topic label for each, and wants to: cut and stitch the segments into one
  long-form 16:9 horizontal video (typically 8+ minutes — NOT a vertical short /
  Shorts reel), burn a clean top-left topic label (dark red + grey) on each
  segment, re-calculate an SRT to match the new highlight timeline, and/or bake
  styled subtitles (white bold text on a dim translucent box, lower third) into the
  video. Also covers cutting individual standalone clips. Trigger on: 精華影片,
  剪精華, highlight video, "extract these segments", "burn the labels", "bake the
  subtitles", "re-time the SRT", "cut a clip from HH:MM:SS to HH:MM:SS".
---

# Highlight Video Producer

Turns a long live recording into a polished **long-form 16:9 horizontal highlight
video** (a regular landscape YouTube video, typically 8+ minutes) with on-screen
topic labels and burned-in subtitles. This is **not** a vertical Shorts/reel maker —
the source aspect ratio is preserved and nothing is cropped. All steps are driven by
one `segments.json`.

**Output:** 16:9 horizontal, same resolution as the source (e.g. 1280×720), long-form
(often 8–20 min). No vertical/Shorts cropping or reframing.

This pairs with the project rule for **choosing** topics from an SRT (count topics,
prioritise by viewership data, drop anything under ~9 min). This skill handles the
**production** once the time codes + labels are decided.

## What to get from the user
1. **Source video** path (e.g. `Chiu20260612.mp4`).
2. **Segments**: for each, a time-code range (`start` → `end`) and a short **label**
   (the topic, a few words). Ranges may be far apart; list them in playback order.
3. **Subtitles (optional)**: an SRT to bake in. Either re-time the source SRT (step 6)
   or use a user-edited highlight SRT (e.g. `*_final.srt`).

## Environment
- Needs `ffmpeg` / `ffprobe` and **Pillow** (labels). CJK font: Noto Sans CJK,
  face index 4 = **HK** (HK Traditional, default), 3 = TC, 2 = SC.
- Uniform encode so segments concat losslessly: **libx264 veryfast CRF 21, yuv420p,
  AAC 160k / 44.1 kHz stereo, +faststart**.
- **Shell timeout (~45s) & no persistent background jobs.** Encode in BATCHES with
  `--range "1-4"`, `"5-7"`, `"8-10"` (~5 min of footage per call), then concat.

## Workflow
Work in a scratch dir. Replace `$SRC` and `$CFG` accordingly.

```
# 0. Probe the source (resolution / fps / duration / HK font present)
python3 scripts/highlight.py probe --src "$SRC"

# 1. Write segments.json  (see scripts/example_config.json for the schema)

# 2. Render the top-left labels
python3 scripts/highlight.py labels --config "$CFG" --outdir labels

# 3. Cut + overlay labels, IN BATCHES
python3 scripts/highlight.py cut --config "$CFG" --src "$SRC" --range 1-4
python3 scripts/highlight.py cut --config "$CFG" --src "$SRC" --range 5-7
python3 scripts/highlight.py cut --config "$CFG" --src "$SRC" --range 8-10

# 4. Concatenate the labeled segments into the 16:9 long-form video
python3 scripts/highlight.py concat --config "$CFG" --out highlight.mp4

# 5. Re-time the source SRT onto the highlight timeline (always produce this)
python3 scripts/highlight.py recut-srt --config "$CFG" --src-srt source.srt --out highlight.srt

# 6. (Optional) Bake subtitles. Use the recut SRT OR a user-edited *_final.srt.
#    Burns per segment on top of the labeled segs/ files, IN BATCHES.
python3 scripts/highlight.py subs --config "$CFG" --srt highlight_final.srt --range 1-4
python3 scripts/highlight.py subs --config "$CFG" --srt highlight_final.srt --range 5-7
python3 scripts/highlight.py subs --config "$CFG" --srt highlight_final.srt --range 8-10
python3 scripts/highlight.py subs-concat --config "$CFG" --out highlight_subbed.mp4

# Standalone clip (no config needed)
python3 scripts/highlight.py clip --src "$SRC" --start 00:39:14 --end 00:39:19 --out clip.mp4
```

## Brand style (matches the channel)
- **Labels** (top-left, 44,40): charcoal-grey rounded panel (#222224, ~92% opaque),
  dark-red left accent bar (#9E1B1B), white **HK Bold** text. Sits clear of the host's
  own lower-third. Tune via `label_style` in the config.
- **Subtitles**: white **bold** (Noto Sans CJK HK), centred lower third, on a **dim
  translucent black box** that hugs each line (ASS `BorderStyle=3`, box `&H4D000000`
  ≈ 70% opaque), so it reads on any background. Tune via `subtitle_style`.
  Colour format is ASS `&HAABBGGRR` (AA: 00=opaque, FF=transparent).

## Verify before delivering
- `ffprobe` the final duration == sum of segment durations (also printed by `recut-srt`).
- Sample frames at a few segment boundaries and **read the images** to confirm both
  the label (top-left) and subtitle (lower third) render correctly on different
  backgrounds (host shot, on-screen graphic, B-roll).
- Save finals to the user's project folder and present them.

## Gotchas
- Source SRT may contain 同音字 / 錯字 from auto-transcription — keep text as-is
  unless the user asks to fix it.
- Time codes are often back-to-back (`10:12` then `10:13`); duration = end − start,
  offsets are derived automatically in listed order.
- Keep TC vs SC consistent for the HK audience (e.g. 尹錫**悅** not 悦); flag fixes.
- If a long mixed CJK/English line overflows, the ASS uses smart wrap (WrapStyle 0);
  lower `subtitle_style.font_size` slightly if needed.
