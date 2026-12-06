# Images: halftone cut-outs

Every object on the board is a black-and-white halftone cut-out with a white sticker edge, like a
newspaper photo cut out with scissors. Codex makes the objects; real photos are halftoned to match.

## Plan before generating
- After the script, list the objects each chapter needs (hero object first, then props for each stage).
  Reuse objects across chapters (EPL used 21 cut-outs from 4 images).
- Group into sheets: **2×2 sheets for large objects** (buildings, a stadium, a desk phone, a dish),
  **3×3 sheets for small props** (ball, envelope, gavel, coins). Usually 2 × 2×2 + 1–2 × 3×3 = 3–4 images.
- Cap: 9 Codex images per session, counting redos. One batched `codex exec` run for all sheets
  (follow the `codex-imagegen` skill's command: prompt file, `< /dev/null`, low reasoning effort).

## Sheet prompt (proven)
```
landscape 3:2. A 2x2 sheet of four separate objects, each centred in its own quarter of the image with wide
pure white space around it, no grid lines, no borders, objects never touching each other or the image edges.
Top-left: <object, view, era details>. Top-right: <…>. Bottom-left: <…>. Bottom-right: <…>.
Style: black-and-white halftone newspaper photograph cut-outs with coarse visible halftone dots and high
contrast, except <one object> keeps its <red paint>. Pure white background, no text, no drop shadows.
```
3×3: "landscape 3:2. A 3x3 sheet of nine separate small objects, each centred in its own cell…", objects
named row by row. Keep one colour exception per sheet at most (it becomes an accent on the board).
Never ask for logos, crests, real people's faces, readable text or maps.

## Slice
1. Copy the PNGs to `<project>/assets/img/raw/` as `sheet-a.png`, `sheet-b.png`…
2. Write `assets/img/raw/sheets.json` with even splits first
   (1536×1024 2×2: `xs [0,768,1536]`, `ys [0,512,1024]`; 3×3: `xs [0,512,1024,1536]`, `ys [0,341,683,1024]`).
3. `uv run --with pillow python <skill>/scripts/slice_sheets.py <project>`.
4. Look at every cut-out (Read the PNGs). If a neighbour's edge leaked in, move that cut line by eye and
   re-run (EPL: the phone sheet's row split moved to y=470). White inside an object stays (edge flood fill).

## Real photos
Only with a licence that allows it (Wikimedia Commons CC BY / CC BY-SA, public domain, press kits), and
credit them: a `.src` line on screen and an "Image credits" line in the description.
1. Cut out: `npx hyperframes remove-background in.jpg -o cut.png` (see `/media-use`).
2. `uv run --with pillow python <skill>/scripts/halftone.py cut.png assets/img/<name>.png [--red-mix 0.4]`.

## Maps and documents
- Codex maps aren't geographically exact. For a real place use a real map (Google Maps embed captured in
  the browser, or Natural Earth outlines drawn as SVG), typeset in the board's style.
- Reports, laws, headlines: typeset them (Playfair title, Oswald body) with the outlet and date in a `.src`
  line, rather than generating or screenshotting a fake page.
