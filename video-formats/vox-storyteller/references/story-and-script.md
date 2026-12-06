# Research, storylines, SPEC and script

## Research
- Start wide (Wikipedia for the skeleton and its citations), then confirm every number, date and quote
  in a primary or reputable source: official bodies and their reports, legislation, company filings,
  Deloitte-style annual reviews, contemporary press (BBC, Reuters, AP, FT, The Athletic, SportBusiness…).
- Two sources for any figure that carries a chapter. Where sources disagree, use the safer one or leave
  the number off screen (EPL: ITV's 1992 bid varied by source, so it was never shown).
- Note dates of projections and seasons exactly ("2022–25 cycle, projected at sale").
- Paywalled or Cloudflare sites (AP, some papers): read them in the in-app browser.
- Keep the fact list in `SPEC.md` under "Facts used", each with its source; the script's source list is the
  final version.
- Sensitive topics (crime, deaths, ongoing cases): say "alleged" / whose claim it is, show an as-of date
  ("截至 / As of <date>"), no faces of victims, no violence shown. Ask Jansen if a framing is in doubt.

## Three storylines (`Vox News Video/STORYLINES_<SLUG>_<YYYY-MM-DD>.md`)
Follow the `hyperframes` skill's `references/story.md`. Layout used for both films so far
(full example: `reference-impl/epl-STORYLINES.md`):
- **Brief** (one line), **the one thing to remember** (one sentence), **the spine** (one real thing carried
  from start to finish, e.g. the price of watching), **chapter skeleton** (9–11 shared, verified beats).
- Then A, B, C: three different films on that skeleton, each with Device, Form, a paragraph, the
  **first two seconds**, Beats, Look, Sound. Make them truly different (a moment in someone's day across a
  board; the object is the explanation; type/broadcast graphics carry it).
- Recommend the one with real people and one real moment a stranger will remember. Proceed with it
  without waiting (his standing instruction); he can switch at Studio review.
- The house look (`look.md`) fits A-type storylines best; a B/C pick keeps the type, palette rules and
  motion but changes the board for that film's device.

## SPEC.md (in the project)
Lines, each a number not an adjective (full example: `reference-impl/epl-SPEC.md`):
GOAL (the one-line takeaway) · OUTPUT · TIME (frames, VO voice and words) · LOOK (board, panel grounds,
ink, red use, **the film's accent** and what it marks, type sizes, cut-out medium) · OBJECTS (the hero
object and how it threads the board) · MOTION (eases and durations from `look.md`) · SHOTS (chapter seams
once known) · BANNED · QA. Then "Facts used" with sources.

Pick the film's accent from the subject (EPL: Premier League purple #37003c + lime #00ff85 underline for
every £ figure; offside: linesman-flag yellow #ffd400 for every line). One accent, one meaning, nothing else
in that colour.

## SCRIPT.md format (read by build_vo.py)
```
# Script — <title>

## c01 — Cold open: <the moment>
On the evening of {18 May 1992|the eighteenth of May, nineteen ninety-two}, / the chairmen ... / By the end of the night, Sky had won.

## c02 — Title
...

---

## Sources
- claim: source, source
```
- `## cNN — Title` per chapter (em dash). c01 = cold open on one real moment; c02 = short title card
  (the question the film answers); c03…c(n-1) = the story; last = a 4–5 sentence ending that lands the
  one thing to remember. 10–12 chapters.
- ` / ` marks a beat: a visual change. Aim for one beat every 3–6 s; every sentence has at least one.
- `{shown|spoken}`: captions show the left side, Kokoro says the right. Use it for every figure and date
  (`{£6.7 billion|six point seven billion pounds}`, `{2024–25|twenty twenty-four to twenty-five}`) and for
  names Kokoro will mangle (`{Isak|Ee-sack}`). Outside braces, write numbers as words.
- Everything after the first line that is exactly `---` is ignored by the voice (put sources there).
- Length: ~130 spoken words per minute including the pauses → 1,050–1,100 words for 8 min
  (EPL 1,067 words = 8:15; offside 951 = 7:04).
- Voice: short declarative sentences, one idea each, concrete nouns, no "In this video". The cold open
  starts mid-scene. Questions turn chapters ("Which brings us back to that night in May.").
- HK angle where it is true and natural (EPL: a 3 pm UK kick-off is 11 pm Saturday in Hong Kong).

## Fact pass (after the script, before the voice)
Read the finished script line by line against the source list: every number, date, name, quote and
superlative ("record", "first", "biggest"). Fix the script, not the captions.
