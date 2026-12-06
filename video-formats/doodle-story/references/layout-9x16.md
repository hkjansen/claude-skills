# 9:16 frame layout (1080 × 1920)

| Band | y range | Holds |
|---|---|---|
| Reels/Shorts top bar | 0–140 | nothing |
| Series header (index) | 150–222 | "Doodle Story" pill (left), @janstechblog (right) |
| Content | 260–1240 | the scene's drawings; x 60–1020 |
| Caption (index) | 1270–1390 | one line, 52 px, ≤ 18 CJK chars (build.py splits at punctuation) |
| Source line (index) | 1412–1462 | 「來源：…」 grey 30 px, per scene |
| Platform UI | 1500–1920 | leave empty (caption/username/audio overlays) |

Right-edge buttons (like/comment/share) cover roughly x > 960 from y ≈ 1100 down: keep key marks left of that low on the frame.

Reusable building blocks that read well at phone size:
- Title / question top-left at y 262, 62–68 px.
- Stacked option panels: `S.rect(60, y, 960, 250, 24)` with a small illustration left (x ≈ 140–260; a drawn object, not a generic icon), label at x 320 (62 px),
  grey sub-label below (38 px), ✓/✗ at x ≈ 930. The correct option is the last panel, re-boxed in `orange fat`.
- Two-item comparisons: items at x 80–480 and 600–1000.
- Characters (Jansen poses): ~360–440 px wide on the right (x ≈ 620–1020), only where there is room.
- People: head-and-shoulders bust (`circle` + shoulder `path`); avoid stick figures with boxes/caps.

# 16:9 companion cut (1920 × 1080, for YouTube)

Make it after the 9:16 VO version: copy the project to `hf-<slug>-16x9/`, set `W, H = 1920, 1080` and `MAXLEN = 30`
in `tools/build.py`, swap the frame-furniture block in `assets/wb.css` for the 16:9 bands below, and re-lay out
each `compositions/sN.html` **keeping every `C[i] + offset` timing**. Voice, captions, sources and warp then carry over
unchanged (the audio silence map should match the 9:16 render exactly).

| Band | y range |
|---|---|
| Series pill / handle | 34–98 (pill left x 60, handle right) |
| Content | 130–870, x 60–1860 |
| Caption | 890–990 (50 px) |
| Source line | 1004–1048 (28 px) |

Wide-frame patterns: options as three columns (x 60 / 680 / 1300, w 560) with the correct one on the right;
inputs → engine → outputs left-to-right; the character can stay on the right edge in most scenes.
The header handle ellipse for "follow" sits at about (1745, 68).
