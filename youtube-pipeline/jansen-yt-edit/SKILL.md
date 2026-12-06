---
name: jansen-yt-edit
description: Edit a long-form @JansenLu YouTube video in HyperFrames from his StreamYard talking-head recording, start to delivery. Covers SRT cleanup to 書面語 (no 詞語 split across lines), the edit proposal, 1.2× source prep, the channel brand kit (channel intro after the hook, subscribe pill every ~5 min, handles tab, name tab, layouts, full-screen demos, burned-in captions, music), Studio approval, a disk preflight that lists obsolete files to free space, render and −14 LUFS mastering, and delivery (final MP4 + SRT, chapters, teaser-style description with the Patreon line, FB post via story-first-writer, 4:5 teaser). Use whenever Jansen asks to edit, cut, build, render or package a YouTube video for his channel, hands over a new recording or SRT in the Jansen YT Channel folder, or asks for the intro, subscribe button, chapters, description, FB post or teaser of a video, even if he doesn't name the skill. Not for 9:16 doodle explainers (doodle-story) or travel reels (jansreel).
---

# Jansen YT edit: recording → finished YouTube package

Jansen records a Cantonese talking-head video in StreamYard (16:9 with a name tag and watermark),
sometimes with screen share and test clips. This skill turns that into a motion-graphics edit in
HyperFrames with his channel's fixed brand elements, then renders, masters and packages it.

Each video gets its own theme and scenes; the skill supplies the frame around them: the workflow,
the brand kit, the caption rules and the delivery set. Content decisions (what to cut, what is fact,
how a topic is framed) belong to that video and go in its EDIT_BRIEF, never into this skill.

Read alongside: the `hyperframes` and `hyperframes-cli` skills for the framework itself.
- `references/brand-kit.md`: intro, subscribe pill, handles, name tab, layouts, captions, music, outro
- `references/srt-rules.md`: SRT cleanup and the 詞語-split rule
- `references/render-and-master.md`: preflight, render, audio mastering
- `references/delivery.md`: chapters, description (with the Patreon line), FB post, 4:5 teaser
- `references/gotchas.md`: screenshots, Codex images, footage, build hygiene
- `reference-impl/`: the GrokBot build script and template, a complete working example of the kit

Scripts (`<skill>` = `~/.claude/skills/jansen-yt-edit`):
| Script | Does |
|---|---|
| `srt_tools.py check/clean/wrap` | Cantonese gate, 詞語-split finder, mechanical clean, safe wrapping |
| `prep_source.py` | cuts + 1.2× → `main.mp4`, `voice.m4a`, `keep.json`, working SRT |
| `edl.py` | raw → output time map with inserts; subscribe-slot picker |
| `snap_cuts.py` | snaps insert/cut points to real pauses |
| `capture.py` | website screenshots with highlight boxes (run from the project) |
| `build_fonts.py` | Noto Sans TC subset (run from the project) |
| `preflight.py` | disk check + obsolete-file candidates before render |
| `master_audio.py` | −14 LUFS / TP ≈ −2 master, video copied |

`srt_tools.py` runs with `uv run -q --with jieba --with opencc-python-reimplemented python -W ignore`.

## Ground rules (from Jansen's reviews)

- **He approves in Studio before anything renders**: style frames, then sections, then the full cut.
  Not even a test render without his go. He reviews visually; a render costs 30–40 min of a
  near-full disk.
- **Screen recordings go full screen** unless a panel sits beside them. Framed demos are too small to read.
- **Cuts land on real pauses.** SRT end times run ~0.3 s early; snap with `snap_cuts.py`.
- **Captions are 書面語 and never split a 詞語** across cues or lines (see `srt-rules.md`).
  The Cantonese check is a hard gate on every caption, card and post.
- **The signed-off SRT is frozen.** Builds read it; nothing rewrites it. If he edits it by hand,
  his file wins.
- **Keep his opinions.** Don't cut his views as "tangents" without asking; propose cuts, he decides.
- **Credit licensed images** on screen and in the description.
- **Delivery copy teases, never spoils.** Description, FB post and teaser make people want to watch;
  none reveals results, scores or the verdict.

## Workflow

### 0. Start
- Read the video folder: recording, SRT, clips, any notes or story doc
  (`Video_Story_*.md`, `Script_*.md` in the channel folder), and the project memory if it exists.
- Check `_skill-updates/` for a newer version of this skill (Cowork workflow rule).
- Create the Notion task (Tasks DB in 🗂️ Task Tracker, Type: Claude Automated, Status: Running).
- `EDIT_BRIEF.md` in the video folder is the running log of decisions, paths and status. Update it
  at every step so another session can resume from it.

### 1. Captions
Clean the SRT per `references/srt-rules.md`: glossary, 書面語 rewrite, `srt_tools.py clean`, then
`check` until it is clean (Cantonese, 詞語 splits, width). Send Jansen the clean SRT and a short list
of what you changed or weren't sure of. After his sign-off: back it up and freeze it.

### 2. Edit proposal (`EDIT_PROPOSAL_v1.md`)
Watch/skim the recording against the SRT, then propose:
- theme and palette (default channel palette or a video-specific theme), style-frame ideas
- layout per section (A framed / L side panel / P face circle / F full screen), shot list,
  screenshots and assets needed, panel content
- cut list with raw times and reasons (false starts, repeats, off-topic; his opinions stay unless he says)
- where the channel intro goes, speed (default 1.2× talk, 1.0× clips), music
- fact flags: claims to verify before they go on screen
- open decisions as a short numbered list he can answer by number
Wait for his answers; record them in EDIT_BRIEF.

### 3. Build
- `npx hyperframes init` a project `hf-<slug>/` in the video folder (see the hyperframes skills).
- `prep_source.py --project hf-<slug> --src … --srt … --cut … [--trim-pauses]`.
- `assets/data/inserts.json` for the intro and clips, snapped with `snap_cuts.py`.
- Copy the brand assets in: `assets/icons/si-*.svg`, `assets/music/…`, `assets/sfx/…`, the intro MP4.
- Write `tools/build.py` from `reference-impl/` (EDL in raw seconds, layouts, handles, name tab,
  subscribe pills via `edl.pick_subscribe_times`, captions from the frozen SRT wrapped with
  `srt_tools.wrap`), then `build_fonts.py`, then `npx hyperframes check`.
- Build the cold open + 3–5 style frames first → Studio (`npx hyperframes preview --background`)
  → his sign-off → full film → his review passes. Log each pass's notes in EDIT_BRIEF.

### 4. Render
Only on his explicit go. Follow `references/render-and-master.md`: preflight (disk + obsolete files,
Trash only what he approves), check, render in the background, `master_audio.py`, verify.

### 5. Deliver
Follow `references/delivery.md`: final MP4, final SRT, chapters, teaser-style description with the
Patreon paragraph verbatim, FB post via `story-first-writer`, 4:5 teaser (Studio approval before its
render too). Then Notion → Complete, update memory, and reply with links to every file and its folder.
