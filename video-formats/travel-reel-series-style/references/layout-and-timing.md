# Layout And Timing Reference

## Example Timeline

For a 25-30 second reel with multiple videos and photos:

- Opener hero image/video: 3.0-3.5s
- Main clips: 3.5-5.5s each, depending on available footage
- Ending photo/info card: 4.0-5.0s
- Crossfades: 0.35-0.5s

Text should be readable for at least 3 seconds after its entrance animation.

## Opener Coordinate Pattern

For `1080x1920`:

- Use a dim box around 75-85% of canvas width.
- Place the box center or lower-center depending on faces and background detail.
- If a face is near the vertical center, move the box lower and keep the face visible above it.
- Large logo: center x around `540`; width around `520..650` for a signature look.
- Series label: smaller than the place name.
- Location title: largest text, usually near the lower part of the box.

Adjust down if the box covers the face. Adjust opacity down if the subject’s body or destination detail becomes too dark.

## Caption Coordinate Pattern

Use large text. For `1080x1920`:

- Left margin around `80..100`
- Mid-screen caption y around `650..850`, adjusted for safe zone and subject placement
- Tag font around `34..38`
- Main font around `52..58`
- Keep single-line main captions when possible.

Animate overlay text with:

- Fade in alpha: 0.4-0.5s
- Slide from left: 28-40px
- Fade out alpha: 0.4-0.5s

## Ending Card Coordinate Pattern

For `1080x1920`:

- Dim full-screen overlay.
- Logo or series mark near upper-middle.
- Save cue below the mark.
- White translucent info card in the readable safe area.
- Row label font around `36..40`.
- Long transport/access rows may need font around `30..34`.

## QA Checklist

Before delivery:

- Verify final duration is within user target.
- Extract proof frames for opener, one caption, and final card.
- Check no text covers face unless intentionally over torso/background.
- Check captions stay inside IG safe zone.
- Check captions can be read on a phone screenshot.
- Check the final file is vertical `1080x1920`, H.264, AAC.
