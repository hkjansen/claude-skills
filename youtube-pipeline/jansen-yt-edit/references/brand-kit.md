# Brand kit: what every @JansenLu video carries

These pieces are the same in every edit. The video's own theme (colours, metaphor, scene designs)
changes per video; this kit sits on top of it. Working code for all of it is in
`reference-impl/grokbot_build.py` + `reference-impl/grokbot_film.template` (GrokBot edit, 2026-10-27);
copy from there instead of redrawing.

## Canvas and type
- 1920×1080, 30 fps. Talk footage at 1.2× (pitch kept); demo/test clips at 1.0×.
- Chinese: Noto Sans TC, subset per project with `scripts/build_fonts.py` after every text change
  (source font: `~/Documents/Cowork/01_Active Projects/motion graphics/cheatsheet/NotoSansTC.ttf`).
  Latin: Inter (bundled with HyperFrames). All on-screen Chinese is 書面語.
- Default palette (GrokBot, Banana 2.1): dark red `#7A1E26`, cream `#F7EBC3` / paper `#FCF6E4`,
  pastel orange `#F4B183` (hot `#C25A17`), grey `#D8D5D0` / grey-ink `#5E5A57`, optional blue `#8FB3D9`,
  ink `#2A2224`. A video may use its own theme (Claude Duet used "Morning Brief"), proposed in the
  edit proposal and approved by Jansen.

## Channel intro (15 s)
- File: `~/Documents/Cowork/01_Active Projects/Jansen YT Channel/YT Intro/hf-yt-intro/renders/Jansen_YT_Intro_15s_v2.mp4`
  (has its own music; copy to `assets/footage/intro.mp4`). Use the newest render in that folder;
  check with Jansen if there is a newer version than v2.
- The stats on the intro's screens (+312%, 12.4K, 2,431 mentions) are illustrative mock screens, not placeholders
  (Jansen 2026-12-08). Don't ask for real numbers or flag them.
- Placement: after the hook, never at 0:00. Put it where the hook has landed and the viewer has
  decided to stay. GrokBot: after 「整個過程非常直接」 (~2:25). Claude Duet: before
  「第一件需要了解的事情是」. Propose a point, Jansen confirms.
- Insert it via `assets/data/inserts.json` (`[[raw_time, 15.0, "intro"]]`), cut on a real pause
  (`scripts/snap_cuts.py`). Split the face footage around it; pause the music bed while it plays;
  a caption cue that straddles it keeps only its longer side.

## Subscribe pill (every ~5 min)
- Red pill bottom-right (`right: 312px; top: 800px` over Layout A): YouTube icon in a cream circle,
  「訂閱 @JansenLu」 flips to 「已訂閱 ✓」 when a cursor clicks it (+ `pop.mp3` at 0.3), bell wiggles,
  slides out after 5 s.
- Times: near 5:00, 10:00, 15:00 (and 20:00 for long videos), each on a free talking-head moment:
  no side panel, no full-screen scene, no insert, not in the cold open or outro. Use
  `edl.pick_subscribe_times(total, busy, start)`. Print the chosen times in the build output so
  Jansen can see them.

## Social handles tab
- 「[FB][IG][Threads] @janstechblog │ [YT] @JansenLu」, cream text on red, pill centred at the top
  (`top: 40px`), icons from `assets/icons/si-*.svg` (simple-icons).
- Shows whenever the framed face (Layout A/L) is on screen; hidden on full-screen scenes (F),
  inserts and the intro.

## Face window and layouts
StreamYard recordings are 16:9 with a name tag bottom-left and a watermark top-right.
- **A – framed**: window 1344×756 at (288,132), radius 22, footage punched in 1.12× on the talking
  head. Name tab 「Jansen Lu 數碼行銷顧問」 bottom-left covers the StreamYard name tag; a chip
  top-right (e.g. Test 1/2/3, chapter) covers the watermark.
- **L – side panel**: window shifts left and scales 0.74 (`x:-318`), card on the right
  (left 1196, top 196, 664×676). Panels are where explanations, lists and scores live.
- **P – face in a circle** (Claude Duet): 380 px live-face circle bottom-right over a full-screen
  graphic; the graphic keeps x>1440 & y>600 clear.
- **F – full screen**: screen share / demo footage alone fills the frame (`scale 1.42857, y +30`,
  radius 0); handles hidden, captions on a dark pill. Rule from Jansen: any screen recording is
  full screen unless a panel sits beside it, because framed demos are too small to read.
- Layout changes animate 0.6 s `power3.inOut`.

## Captions (burned in)
- Source: the signed-off clean SRT, read-only (see `srt-rules.md`). Build reads it, never writes it.
- Bottom band: one line ≤ 17 CJK-width units, or wrap to 2 lines at a safe point
  (`srt_tools.wrap`), 700 weight ~46 px, ink on cream / cream on red; on full-screen demos a dark
  pill behind the text. Scene content keeps clear of y > 830.
- Line breaks only at `safe_breaks()` positions: never inside a 詞語.

## Music and sound
- Bed: `assets/music/yeah-smoove-smoove.mp3` (Karneef, YouTube Audio Library, no attribution
  needed). Jansen dislikes hip-hop; R&B/jazz is his taste.
- Levels: 0.26 under his voice in GrokBot after he asked for −20% (Claude Duet: 0.07 under voice);
  outro bed 0.28–0.3; inserts with their own sound (intro 0.8, test clips ~0.8, ducked to ~0.065
  when he talks over them). Pause the bed for the intro and for dramatic black screens.
- SFX (`assets/sfx/`): pop (subscribe click), whoosh-short (layout moves), chime/notification
  (cards arriving), impact-bass (stamps, punch-ins), ping. Use sparingly; 0.2–0.4 volume.

## Outro
- 9–12 s, graphics only: a comment question tied to the video (e.g. 「你給幾分？」), handles,
  bed at 0.28. No end-screen card unless Jansen asks.
