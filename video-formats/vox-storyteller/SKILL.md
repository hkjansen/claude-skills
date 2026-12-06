---
name: vox-storyteller
description: Vox Storyteller — turn a topic Jansen gives into a finished Vox-style 16:9 explainer video in HyperFrames, end to end - research with sources, three storylines, script, Kokoro English voice-over timed per sentence, Codex halftone cut-outs, a kraft collage board the camera travels across (one panel per chapter), burned-in captions, music and SFX, check and frame review, then STOP for his approval in HyperFrames Studio; only after his go - render, −14 LUFS master and the YouTube package (SRT, chapters, titles, description with the Patreon line). Use whenever Jansen gives a topic and asks for a Vox video, Vox-style explainer, "vox storyteller", a 懶人包 / explainer about a topic, or "make a video explaining X", even if he doesn't name the skill. Not for editing his talking-head recordings (jansen-yt-edit) or 9:16 whiteboard reels (doodle-story).
---

# Vox Storyteller: topic → Vox-style explainer

Jansen gives a topic. You run the whole film without stopping, up to a working Studio preview; he
approves there, and only then do you render and package. One approval gate, before render.

The look and the pipeline are fixed (two films made with it: `hf-epl-explainer` on how the Premier
League got rich, `hf-offside-explainer` on how offside was invented, both in
`Jansen YT Channel/Vox News Video/`). Each film supplies its own story, accent colour, objects and facts.

Read alongside the `hyperframes` and `hyperframes-cli` skills (render contract, CLI). This skill's files
(`<skill>` = `~/.claude/skills/vox-storyteller`):
- `references/story-and-script.md`: research, storylines, SPEC, script format, fact rules
- `references/look.md`: board, palette, type, scene kit, motion, how to build a chapter, banned list
- `references/voice.md`: Kokoro settings, respelling, other voices
- `references/images.md`: Codex halftone sheets, slicing, real photos, maps
- `references/review-render-deliver.md`: check, frame review, Studio handoff, render, master, package
- `reference-impl/`: the EPL SPEC, storylines and two finished chapters (copy their patterns)

| Script | Does |
|---|---|
| `setup_kokoro.sh` | one-time: Kokoro venv + model (already set up on this Mac) |
| `build_vo.py <project>` | SCRIPT.md → `assets/audio/vo.mp3` + `vo-timing.json` (run with `~/.cache/hf-kokoro/.venv/bin/python`) |
| `build_captions.py <project>` | timing → `compositions/captions.html` + `captions.srt` |
| `scaffold.py <project> --title … --accent … [--music …]` | timing → board, camera, panels, chapter stubs, audio; safe to re-run |
| `slice_sheets.py <project>` | Codex sheets → trimmed transparent cut-outs (`uv run --with pillow python`) |
| `cutout.py`, `halftone.py` | white-edge cut-out; halftone a real photo to match |
| `master_audio.py raw.mp4 final.mp4` | −14 LUFS, true peak below −1 dBFS, video copied |

## Defaults (use unless his message says otherwise)
- 16:9, 1920×1080, 30 fps; length 8 min (aim 7:45–8:15); English voice-over, Kokoro `bm_george` at 0.93.
- Burned-in English captions; music bed = the channel track
  `~/.claude/skills/jansen-yt-edit/assets/music/yeah-smoove-smoove.mp3` at 0.07 under the voice.
- Project folder `Jansen YT Channel/Vox News Video/hf-<slug>/` (slug = 2–3 English words).
- If he names a length, language, voice, storyline or asks to see mockups first, follow that and stop
  where he asked. Chinese voice-over: see `references/voice.md` (Kokoro's Chinese is not good enough).

## Ground rules
- **No render before his Studio approval.** Not a test render, not a teaser. After his go, render.
- **Every fact has a source.** Numbers, dates and quotes are checked against primary or reputable
  sources before the script is final; the script ends with its source list; on-screen figures match the VO.
- **Name the uncertain.** Projections say "expected", reported figures say "reported", contested claims
  say whose claim it is, illustrative graphics say "Illustrative" on screen.
- **No real faces as generated images, no crests/logos redrawn, no fake newspaper mastheads.**
  Real people appear only as licensed photos (halftoned, credited) or not at all.
- **Any Chinese copy (description, chapters, titles) is 書面語, Traditional, no Cantonese**: scan for
  嘅冇俾佢哋咁喺唔睇諗咩啲嘢 before saving.
- **Codex: at most 9 images per session**, counting redos; plan sheets so 4 are usually enough.
- Write decisions as you go into the project's `SPEC.md` / `REVIEW.md`, so another session can resume.

## Workflow

### 0. Start
- Cowork rules: check `_skill-updates/` for a newer `vox-storyteller` file; read the memory index.
- Create the Notion task (Tasks DB in 🗂️ Task Tracker; Type Claude Automated; Status Running).
- `npx hyperframes usage --json` (say "unknown" if it is); free disk ≥ 10 GB, or warn him.

### 1. Research and story (`references/story-and-script.md`)
- Research the topic on the web; keep facts with sources in the project's `SPEC.md` fact notes.
- Write three storylines to `Vox News Video/STORYLINES_<SLUG>_<YYYY-MM-DD>.md`: three different films
  on one shared, verified chapter skeleton. Mark one recommended **and proceed with it**; he can switch
  at the Studio review.
- `SPEC.md`: goal line, look (this skill's board + the film's accent and hero object), motion, shots, banned.

### 2. Script and voice
- `SCRIPT.md`: 10–12 chapters `## cNN — Title`, " / " beats, `{shown|spoken}` for figures and hard
  names, ~1,050–1,100 words for 8 min, sources at the end. Run a fact pass on the finished text.
- `npx hyperframes init hf-<slug> --example blank --non-interactive --skip-skills` inside `Vox News Video/`.
- `build_vo.py`; read the total. Off target by more than ~5%: edit the script and rebuild (never pad with silence).

### 3. Images (`references/images.md`)
- List every object the chapters need; group into Codex sheets (2×2 large, 3×3 small); one batch run.
- `slice_sheets.py`; look at every cut-out; fix cut lines; real photos through `halftone.py`.

### 4. Build (`references/look.md`)
- `scaffold.py <project> --title "…" --accent "#…" --accent2 "#…" --music <bed>`, then `build_captions.py`.
- Build each chapter in `compositions/cNN-*.html`: 2–4 stages, one visual change per beat, on the beat
  times listed in the stub. Hook visible at frame 0. Sound on stamps, tears and numbers (sfx block).
- After any re-voice: re-run `build_vo.py`, `build_captions.py`, `scaffold.py`, then re-time the beats.

### 5. Check and review (`references/review-render-deliver.md`)
- `npx hyperframes check --json` until no errors; weigh every warning.
- Snapshot every beat (`--at`), look at each frame, fix overlaps, cut-offs, dead stretches, contrast.
- Write `REVIEW.md` (creative calls, what was measured, warnings kept and why, what wasn't checked).

### 6. Studio handoff — STOP
`npx hyperframes preview --background`, open the Studio link in the browser pane, and send him: the link,
the storyline used (and that B/C exist), runtime, voice, open points (unheard pronunciations, music level).
Wait for his notes; apply them; repeat until he says render.

### 7. Render, master, package (after his go)
Render in the background, `master_audio.py`, verify, then the YouTube package: final MP4, SRT, chapters
(zh + en), `Video_Description_<Topic>_<YYYY-MM-DD>.md` with 5 title options, zh + en description and the
Patreon paragraph verbatim. Notion → Complete; save a project memory; reply with links to every file and
its folder. Offer (don't make unasked) the FB post (`story-first-writer`) and a 4:5 teaser.
