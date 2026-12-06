---
name: yt-video-story-builder
description: Turns a validated YouTube video idea — backed by VidIQ research data and the channel's own performance audit — into a full production-ready story doc (data background, title/thumbnail options, hooks, a fully timed narrative outline with bridge lines between beats, a self-critique/sharpening pass, and a Shorts breakdown), written in standard written Traditional Chinese (HK-leaning, no Cantonese vocabulary). Use this whenever Jansen has a video idea that VidIQ has already scored/researched and asks to "develop the story," "build the story doc," "write the outline/hooks/narrative," "做故事構思," or similar — for any of his YouTube videos, not just ones already seen before. Also use it when he asks to update or re-sharpen an existing story doc, or wants primary-source facts verified and embedded into a script for recording. Do not use this for general video-idea brainstorming before VidIQ has scored anything — that's VidIQ's job, not this skill's.
---

# YouTube Video Story Builder

## What this skill does and why it exists

VidIQ (or similar research tools) can score titles, surface keywords, and flag outlier/competitor videos — but it cannot write a story. This skill is the missing half: it takes VidIQ's research output plus the channel's own performance history and turns them into an actual, filmable story document — the thing Jansen reads from or films against.

The core belief behind every step below: don't paraphrase a paraphrase. Research docs summarize sources, and summaries lose the exact number, date, or quote that makes a claim usable on camera — and sometimes lose a contradiction between two sources entirely. Fetching primary sources directly is the single highest-leverage step here; skipping it is the most common way this kind of doc goes wrong.

## Required inputs

Before starting, locate (ask the user if unclear which file/section):

1. **The VidIQ (or equivalent) research doc** — find the specific video idea's section: keyword data, title scores, competitor/outlier signals, cited external sources.
2. **The channel's own performance audit** — this supplies the channel's *proven* structural template (see Step 5) rather than generic YouTube advice. If no audit doc exists yet, ask whether one exists or proceed with general best practice and flag that the structural template is unvalidated for this channel.

## The process

### Step 1 — Pull the relevant research slice

Read only the section of the research doc that covers this specific video idea — not the whole file from memory. Note: keyword volumes, title scores (and any English-vs-Chinese score gap), competitor gaps, outlier videos and their vph, and any cited external articles.

### Step 2 — Verify every cited source at the primary level

For any external article, study, or news piece the research doc references, fetch the actual source directly (WebFetch) and read it — do not trust the research doc's summary of it. This is where the real value gets added: exact figures often differ from a paraphrase (a rounded number, a stale price, a misattributed date), and two sources can quietly contradict each other in ways a summary flattens out.

Do this for every source that will produce an on-screen claim. Skipping a source because "the summary was probably fine" defeats the purpose of this step.

### Step 3 — Extract quotable, recordable facts

For each verified source, pull out the exact quote, figure, and date — not a rounded or reworded version. These will later be embedded directly into the script (Step 7), so precision here matters more than brevity.

### Step 4 — Cross-check sources against each other

With all sources verified, read them again side by side specifically looking for disagreement: does one source's recommended workaround get contradicted by another source's own data? Does one figure conflict with another? This is a distinct pass from Step 2 — Step 2 catches a single source being misquoted, Step 4 catches sources disagreeing with each other. Surface any contradiction explicitly in the doc rather than picking a side silently — Jansen decides how to handle it on camera.

### Step 5 — Map onto the channel's proven structural template

Pull from the channel audit doc (not generic advice):
- The retention pattern that has actually worked for this channel — typically: a specific, verifiable claim stated in the first few minutes, then a hard structural break roughly 50–60% through the video (a recap, "most people get this wrong," or a second example) to prevent the retention collapse the audit likely flagged.
- The title formula this channel's own outlier videos have already validated (e.g. numbered + specific + curiosity-gap + benefit-forward — like the "beat 99%" pattern). Check whether other creators have independently converged on the same formula recently; that's a strong signal it's not a fluke.
- The channel's proven title-language convention (e.g. Chinese-dominant title with the English tool/product name embedded naturally) — but don't apply this blindly. If VidIQ's own title scoring shows a large English-vs-Chinese score gap for this specific topic (common for developer-jargon-heavy topics), say so and propose a hybrid or A/B test instead of overriding the data with the convention.

### Step 6 — Build the doc using the fixed section template

Use this exact section order every time (see `references/doc_template.md` for the full annotated template with example phrasing):

1. `## 數據背景（來自 VidIQ 研究）` — keywords, scores, competitor/outlier signals, momentum
2. `## 題目建議` — 2–3 title options with reasoning per option, one clearly recommended
3. `## Thumbnail 建議` — composition + on-image text
4. `## Hook 選項（開場首 10–15 秒）` — 3–5 options, one or two recommended with reasoning
5. `## 敘事結構（Narrative Structure）` — timed beats (e.g. 0:00–0:15, 0:15–0:45...) each with a `銜接句` (bridge line) into the next beat, and the Step 5 structural break called out explicitly at its timestamp
6. `## 進一步聚焦的建議` — a self-critique pass: 3–5 concrete ways to sharpen or differentiate the concept further, not just praise
7. `## Shorts 拆條建議` — one Short per natural segment/tool/beat
8. Footer citing the source docs used

### Step 7 — Embed recording-ready reference material under each script beat (always, by default)

Under each narrative-outline section that makes a factual claim, paste the exact quote/figure/date from Step 3 directly below it, labeled something like `錄影用參考資料（可直接讀出或改寫）`. The goal: Jansen should never need to cross-reference a separate research doc while filming — the fact he needs is sitting right under the line he's about to say. Do this for every doc this skill produces, not just on request.

### Step 8 — Language QA pass: standard written Chinese only, no Cantonese

This is a mandatory final read-through, separate from writing the content. Re-read the entire doc hunting specifically for Cantonese vernacular vocabulary — it's easy to slip into mid-sentence even when the overall register is correct. See `references/cantonese_check.md` for the specific marker words to check for and their standard-written-Chinese replacements. When in doubt about a word choice, prefer the version a Taiwanese or mainland reader would also recognize, since the audience is HK-leaning but not HK-exclusive.

Do this pass even if the content feels natural while writing it — the errors are the kind that don't announce themselves without a dedicated re-read.

### Step 9 — Deliver and persist

Send the finished doc via file delivery. If the user has a connected project folder for this channel, write the doc there too using the same filename on both delivery and any later revision, so the copy on their machine stays current.

## When updating an existing story doc

If asked to sharpen, re-focus, or fix an existing doc rather than build a new one: re-read the whole current doc first, make the requested change via a targeted edit (not a full rewrite) unless the change is broad enough that a clean rewrite is actually less error-prone, and always re-run Step 8 (language QA) after any edit — a partial edit is exactly how a Cantonese phrase or a garbled character slips back in unnoticed.
