---
name: doodle-story
description: Produce a "Doodle Story", Jansen's 9:16 animated whiteboard explainer for IG Reels / YouTube Shorts (@janstechblog), with HyperFrames. Takes a research/notes .md (plus his character.png) through storyline and hook, Codex line art, hand-drawn scenes with sources on screen, render, and syncing his recorded Cantonese voice-over (sN.m4a) into the final MP4. Use whenever Jansen asks for a whiteboard / doodle / hand-drawn / 白板 explainer video, a Doodle Story episode, turning a research note into an animated explainer reel, or adding his VO recordings to a doodle video, even if he never says "Doodle Story".
---

# Doodle Story: research note → 9:16 whiteboard explainer with Jansen's voice

A Doodle Story is a ≤ 2.5-minute vertical video. A marker hand draws each idea on a white board while
Standard Written Chinese captions run underneath, every scene shows its source, and Jansen's line-art
character reacts. It ends on a sources card. He records the Cantonese voice-over after seeing the silent
cut, and the video is then re-timed to his voice.

The engine is bundled. `template/` holds the drawing library (`assets/wb.js`, `wb.css`), the build script
that turns the narration into timing, captions and audio (`tools/build.py`), font subsetting, voice timing
and two example scenes. `scripts/` holds setup, image cutout, VO token timing, the board/caption audit and
doc writing. `assets/` has the marker hand and four Jansen poses (neutral, pointing, puzzled, thumbs-up).

Read before building scenes: `references/wb-api.md` (drawing API), `references/layout-9x16.md` (frame bands).
Read when something misbehaves: `references/pitfalls.md`.

## Ground rules (from Jansen's reviews; they shape every phase)

- **The board never repeats the caption.** The board carries pictures, numbers and short labels worded
  differently from the narration: the caption says miles and %, the board says km and the $ difference. If the
  board must show the exact sentence (a quote on a drawn screen), hide that caption with the `@@` prefix.
  Viewers read both at once, so duplicates feel like padding.
- **Show concepts as illustrations, not icons** (資訊、概念用視覺化元素呈現，多用插圖，不用單調的 icon).
  Turn each piece of information into a small drawn scene: a phone overheating, a queue of people,
  a wallet leaking coins, not a generic symbol in a box. A plain icon is the fallback only for tiny
  supporting marks (✗/✓, a clock in a corner). Text labels support the drawing; they never replace it.
- **Visual elements interact** (讓視覺化元素之間互動). Elements act on each other instead of sitting side
  by side: an arrow carries an object from A to B, Jansen's character points at or reacts to a drawing,
  one item pushes/fills/breaks/tips another, a number lands on the thing it measures. Each scene should
  have at least one such cause-and-effect moment, timed to the line that explains it.
- **Sources on screen.** Each scene has a source line under the caption, and the last scene is a sources card.
  The post caption carries the links. Without these the story "comes from nowhere".
- **Hook = tension in the first 2 seconds.** No title card and no plain description. Something is on the board at frame 1.
- **When options are compared, the correct one comes last.** Use clean stacked panels: ✗, ✗, ✓.
- **Flow = the viewer's next question.** After the hook, each scene answers what a viewer would ask next,
  and a late scene closes the hook's loop honestly.
- **Facts stay at the strength the research supports.** Reported ≠ confirmed ≠ alleged. If Jansen's wording
  overstates the research, say so and offer accurate options with the same punch.
- Language: Standard Written Chinese (書面語), Traditional characters, never Cantonese in on-screen text.
  Run the Cantonese scan from CLAUDE.md before every delivery.
- Pace: unhurried (~3.7 CJK chars/s), with the hook brisker. Total ≤ 150 s. Simplify content rather than speed up.

## Phase 0: Start the task properly
Follow the CLAUDE.md workflow. Work in `01_Active Projects/Jansen YT Channel/<Episode>/` (usually where
the .md is). Create the Notion task (Tasks DB, Type "Claude Automated", Status "Running"). Read the whole
research .md, noting what is **confirmed / reported / alleged / interpretation**, and look at the character png.

## Phase 1: Storyline, then stop for the hook
Write `STORYLINE_9x16.md` in Chinese:
- One-sentence message.
- 7–9 scenes, each with **畫面** (what is drawn), **旁白** (narration, short lines) and **〔來源〕**.
- Typical arc: hook → evidence → "what is X" → misconceptions (options, correct last) → stakes/tension →
  close the hook's loop → takeaway + comment question + follow → sources card.
- Cut anything that doesn't serve the one message. Jansen prefers fewer facts at a calm pace.

Then propose **3 hook options**, each with: the first 2 seconds of board action, narration lines, why it works,
and its fact basis or risk. Recommend one and **wait for Jansen's pick or his own wording**. If he rewrites
the hook, fact-check it and re-flow the scenes after it so nothing the hook spent is repeated.

## Phase 2: Art (spend as little Codex as possible)
- Reuse the bundled poses (`assets/jansen-*.png`) and hand. They are already cut out.
- List every remaining visual as an illustration (see the ground rule on illustrations, not icons). Draw
  boxes, arrows, charts, people (head-and-shoulders busts), simple objects, clocks, stamps and bubbles in SVG,
  as composed little scenes rather than lone icons. Generate with Codex the illustrations SVG can't do well
  (a specific product, a building, a machine, a map, a richer object scene). Plan them all first, then make
  them in **one** batch via the `codex-imagegen` skill, which caps a session at 9 images. Style suffix: *"black marker whiteboard line drawing, bold clean hand-drawn ink strokes, pure white
  background, no shading, no gray, no color, no text, no letters, single isolated subject centered with
  generous white margin"*. Put `--image` after the prompt and `</dev/null` at the end (see pitfalls).
- Cut out each image:
  `uv run --with pillow --with numpy --with scipy python <skill>/scripts/cutout.py in.png <proj>/assets/img/name.png --size 700`
- Logos: `npx hyperframes media-use resolve --type logo ...`, then copy to `assets/img/logo-<brand>.svg`.

## Phase 3: Scaffold
```bash
bash <skill>/scripts/setup_project.sh "<episode folder>/hf-<slug>-9x16"
```
This creates the HyperFrames project and copies in the engine, the GSAP vendor file, the WenKai font and the hand.
Copy the poses you need into `assets/img/`.

## Phase 4: Script and timing (`tools/build.py`)
Fill `SCENES`: `(id, "來源：…", [narration lines])`, ids `s0…sN`, last = sources card. Use `@@` for a line the
board shows verbatim. Set `TAIL` for scenes needing a longer hold (sources card ≈ 4 s), then run
`python3 tools/build.py`. It prints the total and warns past 150 s; trim narration or tails until under.
Lines over 18 chars split at punctuation automatically. Reword a long line that has no punctuation.

## Phase 5: Scenes (`compositions/sN.html`)
Start from `scene.example.html` / `sources-card.example.html`. Schedule every action at `C[i] + offset`
(design time; it gets warped to the voice later). Follow `references/layout-9x16.md`. Per scene:
- a short title or question (worded differently from its caption);
- visuals that land on the line that mentions them (hand draws while it's being said);
- at least one interaction between elements (GSAP move/tip/fill/push, an arrow carrying something,
  the character reacting), timed to the line that explains the cause and effect;
- fade out a phase's elements completely before reusing the space.
After writing text, run `uv run --with fonttools --with brotli python tools/build-fonts.py`.

## Phase 6: Verify before rendering
```bash
python3 tools/build.py && npx hyperframes check          # 0 errors; caption density warnings are fine
python3 <skill>/scripts/audit_board.py .                  # board vs caption duplicates → reword or @@
npx hyperframes snapshot --at <each scene end − 0.5 s>,<a mid-hook frame> --no-end --describe false
```
Look at the contact sheet. Check for overlaps, text running into neighbours, leftover strokes, and the hand
covering something at the end. Check the frame-1 hook has content. Fix and repeat.

## Phase 7: Render the silent cut and deliver
```bash
npx hyperframes render --quality high --output renders/<slug>-9x16.mp4   # background; ~3–4 min
python3 <skill>/scripts/write_docs.py . "../<Name>_9x16" --names '{"s0":"開場鈎子",...}'
```
Copy the MP4 up to the episode folder. Write `POST_CAPTION_9x16.md`: hook, 2–3 short paragraphs, the comment
question, then 📚 資料來源 with links and hashtags (#DoodleStory, @janstechblog). Run the Cantonese scan.
Grab 3–4 frames from the MP4 with ffmpeg to confirm the render matches the snapshots. Send the MP4 with
`SendUserFile`, list the files as links, and update Notion.

Expect review rounds (hook wording, duplicates, layout tweaks, an icon that looks off). Make the smallest
change, re-check, re-render, and say exactly what changed.

## Phase 8: Sync Jansen's voice-over
He drops `VO/s0.m4a … sN.m4a` (often skipping the sources card) and doesn't follow the script word for word.
**Don't change on-screen text.** Retime to his voice:
1. Copy the clips to `assets/vo/`, then run `python3 <skill>/scripts/vo_tokens.py .`. It prints each clip's length,
   speech onset and a token timeline.
2. Fill `tools/vo_timing.py` per voiced scene:
   - `vo`: the clip length.
   - `tail`: 0.6–1.3 s.
   - `anchors`: when each design line starts in his speech.
   - `caps`: the scripted caption parts in **spoken order** with spoken start times. Keep `@@` lines as `hidden=True`.

   If he swapped two points, swap the caption order, and swap the matching scene blocks' `C[i]` so anchors
   keep increasing. Scenes without a clip keep design timing and get no captions.
3. `python3 tools/build.py` adds the `<audio>` clips, retimes captions and warps the drawings. Then run
   `check`, end-of-scene snapshots and the render (`renders/<slug>-9x16-vo.mp4`).
4. Verify the mix with silencedetect (silences only at scene changes) and check that the output has an audio stream.
5. Deliver `<Name>_9x16_VO.mp4` plus a regenerated SRT (`write_docs.py`), keep the silent cut, update README
   and Notion (Status "Complete").

## Deliverables checklist
`STORYLINE_9x16.md` · `<Name>_9x16.mp4` (silent) · `<Name>_9x16_VO.mp4` (final) · `.srt` ·
`VO_SCRIPT_9x16.md` · `POST_CAPTION_9x16.md` · `README.md` (how to edit/re-time) · project `hf-<slug>-9x16/` ·
Notion task updated · Cantonese scan clean.
