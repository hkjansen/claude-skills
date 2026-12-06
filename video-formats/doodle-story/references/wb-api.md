# Whiteboard helper API (assets/wb.js)

Every scene file is a HyperFrames sub-composition that calls `WB.build(id, (S, C) => { ... })`.
Copy `compositions/scene.example.html` and change the id, the comment and the body.

```html
<template>
  <style>#s3-root { position: absolute; inset: 0; overflow: hidden; }</style>
  <div id="s3-root" data-composition-id="s3" data-width="1080" data-height="1920"></div>
  <script>
    // Scene 3: <what this scene answers>
    WB.build("s3", (S, C) => { /* draw here */ });
  </script>
</template>
```

- `C[i]` = design time (s, scene-local) at which narration line *i* of this scene starts (from `tools/build.py`).
  Schedule everything as `C[i] + offset`. After the voice-over is recorded, wb.js warps these times onto
  the spoken moments automatically, so never hard-code real voice times inside scenes.
- Coordinates are canvas pixels (1080×1920). The SVG layer has the same viewBox, so path coords = screen coords.
- The timeline is built after the handwriting font loads; text is measured off-screen, so scenes that are
  hidden at load time still lay out correctly.

## Factories (create, hidden until animated)
| Call | Makes |
|---|---|
| `S.text(str, {x, y, size, cls, align: "left"\|"center"\|"right", rot})` | handwritten text; `y` = top of the line box; `cls`: `red`, `orange`, `grey` |
| `S.img(src, x, y, w, h)` | image box (`assets/img/...`, logos as SVG) |
| `S.stamp(str, cx, cy, size, rot)` | red rubber-stamp label (recolour via `el.style.color/borderColor = "var(--orange-text)"`) |
| `S.path(d, cls)` `S.line(x1,y1,x2,y2,cls)` `S.rect(x,y,w,h,r,cls)` | SVG strokes |
| `S.circle(cx,cy,r,cls)` `S.ellipse(cx,cy,rx,ry,cls)` | hand-drawn loops (slight overshoot) |
| `S.arrow(x1,y1,x2,y2,cls,bend)` | returns `[shaft, head]`; `bend` curves it (px, sign = side) |
| `S.check(x,y,size,cls)` `S.cross(x,y,size,cls)` `S.underline(x1,x2,y,cls)` | marks |
| `S.el(tag, attrs, cls)` | any SVG element |
Stroke classes: `red`, `orange`, `thin`, `fat` (combine: `"red fat"`). Every text element exposes `el._box = {x,y,w,h}`.

## Verbs (animate; return the end time)
| Call | Effect | Hand follows? |
|---|---|---|
| `S.draw(els, t, dur?, {hand:false}?)` | stroke draw-on (array → drawn in sequence) | yes (unless `hand:false`) |
| `S.write(textEl, t, dur?)` | handwriting wipe left→right | yes |
| `S.reveal(imgEl, t, dur?)` | zig-zag wipe for pictures | yes |
| `S.pop(el, t, dur?, fromScale?)` | scale-in (logos, icons) | no |
| `S.slam(el, t)` | stamp slam + shake (prices, verdict stamps) | no |
| `S.fadeIn(els, t, dur?)` / `S.fadeOut(els, t, dur?)` | opacity | no |
| `S.tl.to / fromTo / set(target, vars, t)` | raw GSAP in design time (warped like everything else) | no |

The marker hand is scheduled automatically from all hand actions: it travels between them, parks off-frame
during gaps over ~1.8 s and exits at the end. The scene wipes out over its last 0.4 s.

## Habits that keep scenes clean
- When a phase ends and new content needs the same space, `S.fadeOut([...])` **every** element of the old phase,
  including underlines and arrows (a leftover underline once cut through a later drawing).
- Keep two hand actions from overlapping in time; the scheduler pushes the later one back.
- Text for numbers/prices uses the same font; `S.slam` sells a price jump better than `S.write`.
- Big orange text uses `--orange-text` (darker) automatically for contrast; strokes keep brand orange.
