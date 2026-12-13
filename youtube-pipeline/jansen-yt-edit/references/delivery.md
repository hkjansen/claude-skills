# Delivery package

Everything lands in the video's folder (next to the source recording), all copy in 書面語,
Traditional characters, no Cantonese (scan for 嘅冇俾佢哋咁喺唔睇諗咩啲嘢 before saving).

## Files
1. `<Video> - final.mp4`: mastered render.
2. `<Video> - final.srt`: captions on the final timeline (for YouTube's subtitle track).
3. `YouTube_Chapters.txt`: first chapter at 00:00, one per section. Titles are written for search
   intent (what a viewer would type), phrased as topics or questions, not answers, so they don't
   give away what the description holds back. GrokBot: Jansen rejected the first set because it
   "read poorly"; aim for natural search phrases.
4. `Video_Description_<Topic>_<YYYY-MM-DD>.md` (in the channel folder): the YouTube description.
5. `FB_Post_<Topic>_<YYYY-MM-DD>.md`: the Facebook post.
6. `<Video> - teaser 4x5.mp4`: the 4:5 teaser.

## YouTube description = a teaser post
Its job is to make people want to watch, not to summarise. Raise the question the video answers;
don't reveal the key points, scores, rankings or verdict. Structure:
- Jansen's form (2026-12-08): 1–2 lines of the situation, a numbered list of the questions the video
  answers, one teaser line (e.g. 「有 4 件事，你必須要知道的！」). Never the test design, method, comparisons or findings.
- An engagement line if the video has one (e.g. score each test in the comments).
- The Patreon paragraph, word for word:

  > 如果你希望支持我繼續提供有價值的內容，可以訂閱我的Patreon，每個月兩杯咖啡的價錢，就有每週主要的Digital Marketing Updates，以及每月三條社交媒體教學／分析影片 https://www.patreon.com/janstechblog

- Chapters (from YouTube_Chapters.txt): one chapter per line, each line starting with its timestamp, inside a
  ```text block in the .md so Markdown never merges them into one paragraph (Jansen 2026-12-08).
- 追蹤更多內容: YouTube youtube.com/@JansenLu, Facebook/Instagram @janstechblog.
- Image credits (e.g. "Elon Musk photo: Steve Jurvetson, CC BY 2.0").
- 4–6 hashtags.

## FB post
Write it with the `story-first-writer` skill (Anecdote → Insight → Application, curiosity gap). The
single goal is the click to watch the video: open with a moment from the making of the video or a
surprising observation, build the open question, and end on the link and a reason to click now.
Never reveal results, scores, rankings or the verdict. If Jansen also wants a results post for after
the video has run for a while, that is a separate request.

## 4:5 teaser (30–45 s, 1080×1350)
- Separate HyperFrames project `hf-teaser-4x5/` in the video folder.
- Picture from a caption-free render of the main film; his voice from `voice.m4a`; captions re-set
  large (safe area for FB/IG feed); own music bed under the voice (~0.07), up for montage beats.
- Shape: hook visible at frame 0 → title / question → 2–4 fast beats → end card with a question
  and greyed placeholders (「?/10」, greyed logos) + 「完整影片 · YouTube @JansenLu」 + handles.
- Never reveals which one wins, the scores or the verdict.
- Master with `master_audio.py` like the film.

## Close-out
- Notion: set the video's task in the Tasks DB to Complete with Last Run date and a one-line note.
- Memory: update the video's project memory (what was delivered, runtime, open items).
- Reply with direct links to each delivered file and to the folder.

## Thumbnail (Jansen's rules, 2026-12-05)
1. **Title on top**, always: one line that teases the click (curiosity gap; never the verdict or results), in the channel's
   original title form: big black headline in a tilted yellow box (#FFD400, −2°, 8 px hard black shadow), red emphasis
   words, plus a tilted red badge for the second half (e.g. 「一張照片」 + 「變出 4 個廣告？」). Never a full-width band.
2. **A picture of Jansen** whose outfit, posture and expression match the video's atmosphere; don't reuse one
   portrait across videos. Generate it with the `codex-imagegen` skill from his reference photo
   (`Gemini vs Claude/thumbnail/src/jansen-cafe.jpg`), within the 9-image cap per session.
3. Screenshots from the video are optional.
4. **Tell a story**: a scene concept, with Codex-generated graphics where it helps, not a template collage.
5. **Logo(s) of the subject app(s)** (crop from a 4× capture of the official page or the app icon; `scripts/capture.py`).
6. **Vary the layout** from video to video: apart from the title on top, nothing has a fixed position.
Build: HTML → headless Chrome at 1280×720 (`<video folder>/thumbnail/src/make.py`); offer 2 options with different layouts.
