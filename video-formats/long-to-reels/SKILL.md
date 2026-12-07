---
name: long-to-reels
description: Turn a long-form recording (Jansen's YouTube talk, a podcast or an interview) into a set of 9:16 Reels / Shorts using two proven templates, A｜完整答案型 (reach) and B｜懸念預告型 (conversion), derived from a frame-by-frame study of The Diary Of A CEO's top Instagram reels. Always works in two stages - first a written clip plan (which moments, which template, title cards, first lines, cut list, caption copy) for Jansen to approve, and only after his approval builds the clips in HyperFrames, renders, masters and delivers them with IG captions. Use whenever Jansen asks to cut Reels, Shorts, 短片, 精華短片 or clips from a long video, episode, podcast or interview; asks for 「A 型 / B 型」, 完整答案型, 懸念預告型 or 「DOAC 模板」 clips; or hands over a recording and says "make reels from this", even if he doesn't name the skill. Not for editing the long-form video itself (jansen-yt-edit), 16:9 highlight compilations (highlight-video-producer), whiteboard explainers (doodle-story) or travel reels (jansreel).
---

# Long video → Reels with the A/B templates

One long recording yields a set of vertical clips. Each clip follows one of two templates that share
the same opening skeleton and differ only in how they end and where the CTA goes:

| | A｜完整答案型 | B｜懸念預告型 |
|---|---|---|
| Job | Reach: plays, likes | Conversion: comments asking for the full episode |
| Topics | 1 | 3–4, stitched |
| Length | 35–100 s | 90–120 s |
| Ending | Conclusion line, then stop | A new key question, the speaker starts answering, hard cut |
| On-screen CTA | None | End card in the last ~4 s |
| Caption CTA | Optional, second paragraph | Always, first line |

Tell them apart by the ending: if it finishes the thought it is A; if it cuts off a new question it is B.

Read before working:
- `references/skeleton.md`: the opening every clip shares (0 s first word, title card, credential tag, captions)
- `references/template-a.md` and `references/template-b.md`: beat sheets, selection rules, caption copy
- `references/plan-format.md`: the exact plan document Jansen approves
- `references/build.md`: HyperFrames build for 1080×1920, brand elements, render and master
- `references/evidence.md`: where every rule comes from and how strong it is (read it when a rule
  conflicts with the material, so you know which rules can bend)

Related skills: `hyperframes` + `hyperframes-cli` (framework), `media-use` (transcripts, music, SFX),
`jansen-yt-edit` (its `scripts/` are reused here: `srt_tools.py`, `snap_cuts.py`, `build_fonts.py`,
`preflight.py`, `master_audio.py`, `capture.py`).

## The two gates

Jansen approves twice, and nothing is rendered before the second approval:

1. **Plan gate.** Stage 1 ends with `CLIP_PLAN.md` and a short message asking for his go. Do not
   create the HyperFrames project, cut footage or render anything before he approves the plan. The
   plan is cheap to change; a built clip is not.
2. **Studio gate.** After building, open the clips in HyperFrames Studio for him to look at. Render
   only after he says go (a render costs real time and a near-full disk on his Mac). If his plan
   approval already says "render directly", that counts as the go.

When he changes something at either gate, update the plan or the build, show the change, and wait
again. Record every decision in `CLIP_PLAN.md` under 決定紀錄 so another session can resume.

## Stage 1: Plan

### 1. Intake
- Find the recording, its SRT/transcript and any notes (story doc, EDIT_BRIEF, glossary) in the
  video folder. If there is no transcript, make one with `npx hyperframes transcribe` (see
  `media-use`), then clean it to 書面語 with `jansen-yt-edit`'s `srt_tools.py` and glossary rules.
  Captions on screen are always 書面語 and never split a 詞語.
- Note who speaks: Jansen alone, or a host and a guest. Two-speaker material unlocks the
  host-question opener, colour-coded host captions and reaction shots; solo material replaces them
  (see `skeleton.md`).
- Ask for the episode's comment keyword (留言關鍵字) if he has one; otherwise propose one, short and
  tied to the topic (DOAC used `watch`, `spy`, `Bernie`).

### 2. Find the moments
Read the whole transcript with timestamps. List candidate moments, then sort them into templates:
- **A candidates**: a clear question or claim answered in one stretch; the answer can be given
  within the first half; works without context. Fill types: 迷思破解, 實證揭秘, 問答清單, 單人金句
  (`template-a.md`).
- **B candidates**: high-stakes or emotional material spread over the episode; 3–4 stretches that
  share one thread; a moment where a big question is asked and the answer starts, which is where the
  clip will cut (`template-b.md`).
- Default set per episode: **1 B + 2–3 A**, published the same day. Fewer if the material is thin;
  say so rather than forcing weak clips.

### 3. Write each clip
For every clip, decide and write down (format in `plan-format.md`):
- template and fill type, source ranges with raw timestamps, topic count
- title card text (the viewer's pain or curiosity gap; question form allowed) and the first spoken
  line verbatim, which must start at 0 s
- credential tag (who is talking, ≤ 10 characters)
- where the title's promise is paid off (seconds and % of runtime; A must pay off in the first half)
- the ending: A's closing line, or B's new question and the exact cut point
- pacing plan: target cuts per 10 s in the middle and how to reach it (B-roll, punch-ins, graphics,
  screenshots); props only where the speaker says "this…"
- estimated length
- IG caption draft in the template's CTA pattern
- facts to verify and anything sensitive

### 4. Self-check, then hand over
Run the checklist at the end of `plan-format.md` against every clip and fix failures before showing
the plan. Then send Jansen the plan with a 3–5 line summary and the open decisions as a numbered
list he can answer by number. Stop and wait.

## Stage 2: Build, render, deliver (after plan approval)

Follow `references/build.md`:
1. Prepare: one HyperFrames project per episode (`hf-reels-<slug>/`), one composition per clip,
   1080×1920 at 30 fps. Cut points snapped to real pauses (`snap_cuts.py`).
2. Build the shared skeleton once (title card styles, credential tag, captions, end card), then each
   clip from its plan entry. Run `npx hyperframes check` (watch `outside_safe_zone`).
3. Studio gate: open the preview, list what to look at (first 3 s, payoff moment, ending), wait.
4. Render each clip, master to −14 LUFS with `master_audio.py`, then run
   `scripts/pace_check.py` on every render to confirm length and cut density match its template.
   Report any miss rather than hiding it.
5. Deliver: final MP4s, a `CAPTIONS.md` with each clip's IG caption ready to paste, the posting
   order, and links to every file.

## Ground rules

- **First frame is the hook.** A face or the title card with the speaker already talking at 0 s.
  No greeting, no logo, no black frame.
- **Keep Jansen's opinions** and the speaker's meaning. Trim for length, never reverse a point to
  make a better hook. A B-clip cliffhanger must be a question the full episode really answers.
- **Facts on screen are checked.** Numbers and claims in title cards or graphics get verified or
  flagged in the plan.
- **Templates are a starting point, not law.** They come from 9 clips of one account
  (`evidence.md`). When the material fights a rule, say which rule you bent and why in the plan.
- **Feed results back.** When Jansen shares views/likes/comments for published clips, append them
  to `clip-results.md` in the channel folder with the template, length, topic count and caption CTA
  position, so the templates can be tuned on his own data.
