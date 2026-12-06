---
name: vox-news-video
description: "Generate a Vox-style animated news/politics explainer video end-to-end: research current events, write a narrated script, synthesize ElevenLabs narration with word-level timestamps, generate paper-diorama style clips via kie.ai (GPT Image 2 stills -> Gemini Omni Flash or Seedance 2.0 Fast video), and assemble the final MP4 with ffmpeg. Trigger on requests like \"generate a vox style video about X\" or \"make a news explainer video, 3 chapters\", or a bare invocation to auto-pick a current-events story."
---

# Vox News Video

Produces a short animated news/politics explainer in the project's "paper diorama" collage
style (see `../../../Vox/image-prompts.md` and `../../../Vox/video-prompts.md`). Every run is
driven by an optional guidance prompt: a story/topic, and a chapter count (default 1, max 4).
If no story is given, pick the best current-events story yourself — but **always research it**,
never write from memory alone.

All pipeline code lives in `../../../Vox/pipeline/`. This skill is the *orchestrator*: you do the
creative work (research, script, shot composition, prompt writing) directly, and you shell out to
`node src/cli.js <command>` for the mechanical work (TTS, timestamp segmentation, calling the
generation APIs, ffmpeg assembly). Never try to hardcode narration or prompt text into the CLI —
it only exists to do deterministic work between your creative steps.

## Before the first run

Check `../../../Vox/pipeline/.env` has real values for `KIE_API_KEY` and `ELEVENLABS_API_KEY`
(get them from https://kie.ai/api-key and https://elevenlabs.io/app/settings/api-keys). If either
is still blank, tell the user and stop — everything else in this skill assumes they're set.
`VOICE_ID`, `DEFAULT_ASPECT_RATIO`, and `CLIP_RESOLUTION` already have sensible defaults there.

## 0. Parse the guidance prompt

From the user's prompt, extract:
- **Story/topic** — if absent, pick a current, substantive news/politics story yourself.
- **Chapter count** — default **1**, max **4**. Each chapter is ~30s of narration.
- **Aspect ratio** — default from `.env` (`DEFAULT_ASPECT_RATIO`, normally `16:9`). Honor an
  explicit ask for vertical/9:16/shorts.

Always research before writing anything, even for a topic the user hands you directly — use
WebSearch (and WebFetch for specific sources) to confirm current facts, dates, and figures. This
is journalism-adjacent content; don't invent numbers or quotes.

Pick a `slug` (kebab-case, short) for this run and set:
```
RUN_DIR = ../../../Vox/pipeline/work/<slug>-<unix-timestamp>
```
All intermediate files for this run live under `RUN_DIR`; nothing here is checked in.

## 1. Write the full script before generating anything

Write the **entire narration across all chapters** as one pass, so the story has a real
throughline — don't write chapter 1, generate it, then improvise chapter 2 later. Each chapter
should land on its own but the sequence should read as one coherent piece (chapter N can
reference or build on what chapter N-1 established).

Pacing: aim for roughly **70–90 words per chapter** (~30s at a natural narration pace). Don't
sweat hitting 30.0s exactly — the segmentation step below adapts to whatever the actual
synthesized duration turns out to be.

Write each chapter's narration text to `RUN_DIR/chapter-<i>/script.txt` (plain text, exactly what
should be spoken — no stage directions, no markdown).

## 2. Per chapter: narration -> timestamps -> clip boundaries

For each chapter `i` (in order):

```
node src/cli.js tts --text-file RUN_DIR/chapter-<i>/script.txt --out-dir RUN_DIR/chapter-<i>
```
Writes `narration.mp3` and `words.json` (word-level start/end seconds, aggregated from
ElevenLabs' character-level alignment).

```
node src/cli.js segment --words RUN_DIR/chapter-<i>/words.json --out RUN_DIR/chapter-<i>/segments.json
```
Deterministically splits that chapter's timing into **4–8 clips**, each **4s or 6s**, boundaries
snapped to word ends so no clip starts or ends mid-word. Read the resulting `segments.json` —
each clip entry has `index`, `engineDurationSeconds` (4 or 6 — this is authoritative, use it
as-is), `speechStart`/`speechEnd`, and the `words` spoken during that clip with **local**
timestamps (0 = clip start).

## 3. Write each clip's prompts

This is the creative core. For every clip in `segments.json`, using its word list as ground
truth for what's being said and when, decide:

**a. What's on screen.** Read the clip's words in the context of the full chapter script. The
visual must genuinely match what's being said at that moment — that's the top priority. If a
clip's shown content wouldn't naturally track with the words unless you called out *when*
something happens (e.g. a 6s clip where a key noun lands at the 3s mark and the visual needs to
hit that beat precisely), reference that word's local timestamp explicitly in the video prompt.
Don't do this by default — only when the clip is long/complex enough that alignment would
otherwise drift. Most clips just need their overall content matched to their overall words.

**b. Public figure or not.** If this clip depicts a real, named public figure:
- `engine = "seedance"` (Gemini Omni Flash is never used for public figures).
- The image prompt must describe them **at a distance** (background/midground, not close to the
  lens — minimal facial/complexion detail) and with **a black bar over their eyes**.
- **Never write their name anywhere** — not the image prompt, not the video prompt. Describe
  them by role/context only ("a tall government official", "a tech executive") to avoid both
  generation failures and identifiable-likeness output.
- If no public figure is depicted, `engine = "omni"`.

**c. The image prompt** (`imagePrompt`), per `../../../Vox/image-prompts.md`: style block
verbatim + a SHOT following that file's formula (background, foreground elements at named
depths, one camera framing, a settle). This is the still frame GPT Image 2 will render from the
project's style reference sheet.

**d. The video prompt** (`videoPrompt`), per `../../../Vox/video-prompts.md`: pick a style block
(A/B/C) appropriate to the beat, write the SHOT/MG/FG/camera/settle, AUDIO (sound-design only —
these clips' own audio is sound effects, mixed low under narration later, never music or VO),
and the matching AVOID block. Keep vox-style context consistent with the chapter's other clips
(same subjects, same palette, vary background/camera per the guideline's own rules).

Collect these into `RUN_DIR/chapter-<i>/plan.json`:
```json
{
  "clips": [
    {
      "index": 0,
      "engine": "omni",
      "engineDurationSeconds": 6,
      "imagePrompt": "...",
      "videoPrompt": "..."
    }
  ]
}
```

## 4. Generate

You can call this once per clip (recommended — lets you look at what came back before writing
the next clip's prompt, e.g. to keep continuity) or once for the whole chapter's `plan.json`.
Either way, already-generated clips are never re-billed or overwritten — it merges into
`manifest.json` by clip index.

```
node src/cli.js generate --plan RUN_DIR/chapter-<i>/plan.json --out-dir RUN_DIR/chapter-<i> --aspect-ratio <ratio>
```

This runs, per clip: GPT Image 2 image-to-image (style reference + your image prompt) ->
upload the result -> the chosen video engine (image as reference for Omni, as direct first-frame
for Seedance) -> download the clip. If a clip's generation looks wrong (e.g. a public-figure
clip came back too recognizable, or content clearly doesn't match the script), rewrite that
clip's prompt in `plan.json` and re-run generate for just that clip.

Repeat steps 2–4 for every chapter before moving on.

## 5. Assemble

```
node src/cli.js assemble --manifests RUN_DIR/chapter-0/manifest.json,RUN_DIR/chapter-1/manifest.json,... --aspect-ratio <ratio> --out ../../../Vox/pipeline/output/<slug>.mp4
```

This does, per chapter: trims the first 0.25s off every clip, normalizes them to one
resolution/framerate, concatenates them, and mixes in that chapter's narration (clip audio —
their own sound effects — stays in at low volume, not muted, under the full-volume narration).
Then it concatenates all chapters and overlays one **randomly chosen** track from
`../../../Vox/pipeline/assets/music/` (skipped with a warning if that folder is empty — tell the
user to drop royalty-free tracks in there if so).

Report the final path (`Vox/pipeline/output/<slug>.mp4`) to the user.

## Hard constraints (don't relax these)

- Clip duration is **only** 4 or 6 seconds — never anything else.
- 4–8 clips per chapter, decided by `segment`, not by you.
- Public-figure clips: Seedance 2.0 Fast only, distant framing, black bar over eyes, name never
  written in any prompt.
- Non-public-figure clips: Gemini Omni Flash, image used as reference only.
- Images always come from GPT Image 2 seeded with the project's style reference
  (`../../../Vox/pipeline/assets/style/style-reference.png`) — the pipeline wires this in
  automatically, you never need to pass it yourself.
- Music is only added once, at the very end, across the whole assembled video — never per clip.
