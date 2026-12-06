# The look: kraft collage board

One kraft board (#a48c66 + 14% fractal grain) the camera travels across. Each chapter is a pinned
1920×1080 panel on it; a dashed cord in the film's accent links the panels. At every chapter seam the
camera pulls back to 0.7 and travels to the next panel in 0.9 s (power3.inOut), so the viewer always sees
how far the story has come. `scaffold.py` builds all of this; you build what is inside each panel.

## Palette
| Token | Value | Use |
|---|---|---|
| board | #a48c66 | the board only |
| newsprint / slate / yellow / sky | #ece6d8 / #d6d0c2 / #f6cf3f / #cfdcea | panel grounds, rotate by chapter (`.bg`, `.bg.slate` …) |
| ink | #15130f | every word that must be read |
| red #e23b26, red-ink #a8231a | stamps and the crisis/negative beats only; red-ink for small red text (contrast) |
| accent / accent-2 | per film (`--color-accent`, `--color-accent-2`) | one meaning only (EPL: every £ figure) |
| grey #4f493f | source lines |

## Type (sizes at 1920×1080)
- Numbers: Anton 400 (`.num`), 160–260 px, tracking 0. Anton is a font file (`assets/fonts/anton-400.woff2`).
- Headlines: Playfair Display 900 (`.head`), 84–120 px, −1%.
- Kickers, labels, chips, captions: Oswald 500/700 (`.kick` +18% tracking uppercase, `.lbl`, `.chip`), 28–44 px.
- Sources: IBM Plex Mono 500 (`.src`) 28 px, grey.
- Floor: nothing under 28 px.

## Scene kit (classes in the root index.html, usable in every chapter)
`.abs` positioned element · `.stage` a full-frame group (one per stage) · `.cut` sticker-edged cut-out
image (6 px white edge + hard 22% shadow) · `.stamp` / `.stamp.accent` · `.chip` / `.chip.accent` /
`.chip.red` · `.card` with `.d` date + `.t` text (timeline cards) · `.tape` masking tape ·
`.uline` underline (`<span class="uline"><i></i><b>£6.7bn</b></span>`, grow the `<i>` with scaleX) ·
`.hl` highlighter (same markup) · `.accent`, `.red` text colours.

## Motion
- Arrivals: expo.out 0.5–0.7 s (`slideX`, `slideY`); stamps: back.out(2) 0.3 s from scale 1.7 (`pop`);
  words: blur-in 0.2 s (`blurIn`); bars: power4.out 1.2 s (`grow`); exits: blur-out 0.25 s (`out`) or the
  whole stage slides off (`tl.to("#cNN-b", { y: -1080 … })`).
- Every cut-out drifts to scale 1.07 over the chapter (in the stub), so a held frame never freezes.
- Landed titles hold still. One move per beat; never more than one thing arriving at once.
- Story-specific moves are what make it Vox: the ball flies into the dish, the ram hits the PAY TV wall
  and the wall shakes (elastic.out), the league sheet's top strip tears away. One per chapter at least.

## Building a chapter (`compositions/cNN-*.html`)
The stub has the helpers, `const S` (panel start), `T(abs)` and the chapter's beats as comments with
absolute VO times. Write every tween at the absolute time of its beat: `pop("#c06-date", 208.6, -2)`.
- 2–4 stages (A, B, C…), each a `.stage` group; stage B replaces A on a beat (`out("#c06-a", t)`).
- Place everything with `left/top` in the `<style>`; GSAP animates only transforms, opacity, filter.
- Land each visual 0.1–0.3 s before its words; numbers land on the word.
- Each stage should read as a poster when paused: one headline or number, one or two objects, a label.
- Kicker on stage A: `Chapter N · <short title>` in the accent.
- c01: the hook object and its headline/number are **visible at frame 0** (the thumbnail and the first
  impression; use `tl.set` or start the tweens at 0 from a visible state).
- c02 title card: the film's question in Playfair 110–120 px on the accent ground.
- Last chapter: callbacks to the hook object, the one thing to remember as a headline, then hold.
- Sounds: add `<audio>` lines inside the `sfx:begin/end` block of index.html (thud on stamps, rip on
  tears, tick when a number lands; volumes 0.45–0.55, ticks 0.45–0.5). Whooshes at seams are automatic.
- Dead stretch (nothing changes for > 3 s): add a real beat (a rule drawn, a highlight, a ring, a chip with
  a fact the VO doesn't say), never decoration for its own sake.

Worked examples: `reference-impl/epl-c06-why-sky.html` (three stages, ram-hits-wall, step bars) and
`reference-impl/epl-c07-money.html`. Those use `.money` / `--color-money`; in new films the kit names are
`.accent` / `--color-accent`.

## Board extras
Inside the `decor:begin/end` block: big faded years or numbers (`<div class="bscrap" data-layout-ignore
style="left:…;top:…">1992</div>`) in the gaps between panels, plus tape strips. Kept on re-scaffold.

## Banned
Dark void grounds; glow, particles, gradients; three cards in a row; KPI grids; everything fading up;
a docked logo; club crests, brand logos or player/celebrity photos redrawn by AI; fake newspaper mastheads
(typeset headlines and quote the outlet in a `.src` line instead); the cream-paper + serif + mono-label
template look without the board.
