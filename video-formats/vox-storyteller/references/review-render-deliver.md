# Check, review, Studio handoff, render, package

## Check
`npx hyperframes check --json` (the JSON may have extra text after it: parse with `raw_decode`).
Fix every error. Warnings normally kept on purpose in this format, say so in REVIEW.md:
- `text_below_floor` only during the 0.9 s camera seams (the whole board is scaled to 0.7).
- `timeline_track_too_dense` on captions (all cues live in one composition by design).
- `duplicate_media_discovery_risk` when one cut-out appears in two stages of a chapter.
Everything else gets fixed: `dead_stretch` (add a real beat), contrast (red-ink for small red text, white
text on the accent), overlaps (move, shrink or z-index), `first_frame_empty` (show the hook at frame 0).

## Frame review
- `npx hyperframes snapshot --at <t1,t2,…>` on every beat landing (≈60–70 frames for 8 min; batch by
  chapter with `--composition cNN` or `--range`). Read each frame.
- Look for: text cut off or under the caption bar (captions sit in the bottom 180 px; keep key text above
  y≈880), objects over labels, a stage still visible under the next, stamps hidden under strips, labels
  squashed, empty first seconds of a stage, anything off the 90% action-safe box.
- Write `REVIEW.md`: creative calls (storyline, voice, images, on-screen facts not in the VO, what is
  marked Illustrative), what was measured, warnings kept and why, not checked (sound unheard,
  pronunciations, music level), weakest shots.

## Studio handoff (the one stop)
- `npx hyperframes preview --background` in the project; `preview --status` to get the port. Open
  `http://localhost:<port>/#project/hf-<slug>` in the browser pane and check it plays.
- Tell Jansen: the link, the runtime, the storyline used (B and C are in the storylines file if he prefers
  one), voice and music, and the open points (names to listen for, music level, anything Illustrative).
  Mention he can also edit in the HyperFrames desktop app (Edit with Framey) if `preview` printed that.
- Apply his notes, re-check, re-snapshot what changed, and hand back. Repeat until he says render.
- Before any change after he has used Studio: `npx hyperframes history --since mine` / `catch-up`, and
  build on his edits.

## Render (only on his go)
- Free disk ≥ 10 GB (`df -h ~`); if short, list big obsolete files (old raw renders, `.hyperframes` caches of
  delivered projects) and Trash only what he OKs.
- `npx hyperframes render -o renders/<Title_With_Underscores>_16x9_raw.mp4 --crf 16` in the background
  (`run_in_background`); 8 min took 16 min. Don't poll; wait for the notification.
- `python3 <skill>/scripts/master_audio.py renders/…_raw.mp4 renders/<Title>_16x9.mp4` (render comes out
  ≈ −19 LUFS; the master is −14 LUFS, true peak below −1 dBFS, video stream copied). Keep the raw file.
- Verify: `ffprobe` (1920×1080, 30 fps, duration, audio), and extract 5–6 frames from the final file
  (`ffmpeg -ss <t> -i final.mp4 -frames:v 1 f.png`) to compare with the preview.

## YouTube package
In the project (`renders/`) and the channel folder:
1. `renders/<Title>_16x9.mp4` (mastered) and `renders/<Title>_16x9.srt` (copy of `captions.srt`).
2. `YouTube_Chapters.txt`: one chapter per story chapter (merge the title card into the cold open), first at
   00:00, times from the panel seams + 1 s rounded down; Chinese (書面語, phrased as topics or questions a
   viewer would search) and an English block.
3. `Jansen YT Channel/Video_Description_<Topic>_<YYYY-MM-DD>.md`: 5 title options (zh, en, bilingual) with a
   recommendation; the Chinese description (teaser: the tension and what the viewer will see, not the
   answer; an engagement question; the Patreon paragraph word for word; chapters; 追蹤更多內容 lines;
   sources line; "插圖由 AI 生成，僅作示意。"; image credits; 4–6 hashtags); then an English version.
   Patreon paragraph, verbatim:
   > 如果你希望支持我繼續提供有價值的內容，可以訂閱我的Patreon，每個月兩杯咖啡的價錢，就有每週主要的Digital Marketing Updates，以及每月三條社交媒體教學／分析影片 https://www.patreon.com/janstechblog
4. Cantonese gate on every Chinese line (嘅冇俾佢哋咁喺唔睇諗咩啲嘢), e.g. `grep -n '[嘅冇俾佢哋咁喺唔睇諗咩啲嘢]'`.
5. Notion task → Complete (Last Run, one-line note). Project memory: folder, runtime, voice, storyline,
   render path, open items. Reply with a link to every file and to its folder.
6. Offer, don't make unasked: the FB post (`story-first-writer`, click-driving, no spoilers) and a 4:5 teaser
   (its own HyperFrames project; Studio approval before its render too).
