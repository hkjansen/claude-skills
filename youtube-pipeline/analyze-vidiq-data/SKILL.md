---
name: "analyze-vidiq-data"
description: "Analyse VidIQ data for a @JansenLu video idea: read the numbers against benchmarks, check fit with the channel, and give a verdict. Use after a VidIQ pull or when Jansen asks what the data means."
---

# Analyse VidIQ Data

## What this skill does

Turns VidIQ numbers into a decision about a video: go, reshape or drop, which angle, which title direction, and how fast. It does not fetch data. Fetching is `yt-vidiq-research`; writing the story is `yt-video-story-builder`. This skill sits between them.

The method has two layers, and every analysis runs both:
1. **Read each number against something** (a reference, a second pull, a competitor, a threshold).
2. **Check it against the channel** (what the audit says is realistic for @JansenLu).

## Fixed details

- Channel: @JansenLu, ID `UC-lhqFJ5Rvs7A7-n7Wge3kQ`. Lane: AI tools for HK/TW marketers.
- Local folder (all output goes here, nowhere else): `/Users/tsanchulu/Documents/Cowork/01_Active Projects/Jansen YT Channel/` (in device_bash: `$HOME/mnt/Jansen YT Channel`). Write files there directly with device_bash.
- Writing rules: no em dashes and no double dashes; British English; Chinese text is standard written Traditional Chinese (no Cantonese); product and feature names stay in English inside Chinese text; be critical, not just agreeable.

## Step 0: Gather the inputs

1. The VidIQ data: the brief or quick-pull file (`VidIQ_Research_*.md`, `VidIQ_QuickPull_*.md`, `Claude outputs/*vidiq*`), or screenshots Jansen supplies (these count as real VidIQ data).
2. Any earlier pull on the same keywords or videos (needed for snapshot comparisons).
3. `JansenLu_YouTube_Channel_Audit_2026-07-26.md` and the latest channel snapshot in any recent brief. Use a newer audit if one exists.
4. The angle Jansen has in mind, and the story doc if one exists.
5. **Date every number.** For a fast-moving launch topic, flag anything older than about two weeks as stale.
6. If a number the decision needs is missing, do not fill it from the web or from memory. Mark it as missing and hand that gap to `yt-vidiq-research`.

## Step 1: Read each number against something

Work through this checklist. Write down the reading, not just the number.

1. **Demand vs competition, never demand alone.** The opportunity is high volume with unusually low competition for that volume. Example: "gemini tts" at 38,143/mo with competition 16.6 was flagged; the umbrella "gemini 3.8" at 377K/mo was not, because competition was about 61 and it was mostly the chat model.
2. **Disambiguate.** Check that the keyword means Jansen's topic: "gemini 3.8" (mostly the LLM), "muse" (mostly the band), "grok ai" (the chatbot, not Grok Bot). Cite only the unambiguous terms.
3. **Below threshold (under 750/mo) is a traffic-route signal, not zero demand.** If every angle-specific keyword is below threshold, the video is a browse-and-share video (Suggested, subscribers, sharing), not a search video. Say so and plan the title and thumbnail for browsing.
4. **Growth is against VidIQ's baseline, not year-on-year.** Never write 按年增長. New products often have no baseline: compare two of our own dated pulls instead, and say that is what the change column is.
5. **Treat sudden jumps on new keywords as possible estimation noise.** Example: "gemini 3.8 flash tts" went from 11,111 to 74,718/mo in four days. Do not call that a trend from two points. Ask for a third pull or a second signal (competitor views, momentum series) before relying on it.
6. **Momentum shape.** Read the views-per-hour series: spiky (topical, move fast, expect decay) or sustained (a real trend).
7. **Competitors: strongest precedent and its gap.** Name the strongest quantified competitor, what it covers and what it misses. Then the HK/TW Chinese-language landscape specifically. Then the open angle, phrased as "no competitor found in this angle/language", never "zero competition".
8. **Outlier score relative to channel size.** A huge outlier on a tiny channel (LL Station's MiniMax Short: 346x on 176 subs) is evidence the topic itself travels. A big view count on a big channel is not.
9. **Decay between two pulls.** Compare the same videos' VPH across pulls. Launch-news videos lost 60 to 95% of their hourly pace within a week while small "tested in my language" videos kept growing. If that pattern shows, drop news framing and frame the video as a test or comparison.
10. **Was the search wide enough?** If competitor searches used only one phrasing or one language, the conclusion is "not checked", not "no competitor". (Grok Bot: searching only 教學-style titles missed about 15 Chinese videos.)
11. **Title scores decide framing only when the gap is clear.** As a working rule, treat a gap of 1 to 2 points as a tie and decide on angle; a gap of about 5 or more ("can Google challenge MiniMax" 83 to 84 vs "ElevenLabs fails" 77) decides the framing. Note whether naming the product costs score, and the ZH vs EN gap.
12. **Survivorship.** Outlier and similar-video results show winners only. Do not claim a format causes success.

## Step 2: Check against the channel

1. **Traffic reality.** Per the audit and the 30 Sep council, about two-thirds of views come from subscribers and search is under 8%. Any "this will win search" claim must be tempered by that.
2. **The normal band.** Most long-form videos land in 150 to 1,600 lifetime views; the typical Day-7 pace is about 3 to 4 views per hour. Say where the idea is likely to land and why.
3. **Breakout pattern.** The breakouts were tied to a fresh launch (ChatGPT Images 2.5) or a practical marketer tool (Grok Bot GEO audit). Say which pattern the idea follows, if either.
4. **Format history.** Straight feature breakdowns underperformed (Nano Banana Pro, 1,218 views); numbered tips with a stakes hook and result-led comparisons did better. Comparisons cost the most production time (14 to 18 hours), so the data must justify them.
5. **Fair comparisons of own videos.** Since 27 Aug 2026 YouTube counts views from the first frame (long-form views about 1.7 to 1.9 times higher). Compare across that date with engagedViews, and compare pace with Day-7 velocity, not lifetime VPH.

## Step 3: Decide

State each of these plainly:
- **Verdict:** go, reshape, or drop.
- **Angle:** the one the data supports, and why it beats the alternatives.
- **Title direction:** the best-scoring framing, and whether to include the product name.
- **Traffic route:** search, browse/share, or subscriber feed. This drives the title and thumbnail.
- **Timing:** how long the window is likely to stay open, based on momentum and how fast competitors are arriving.
- **Shorts potential:** which moments would work as Shorts.
- **If reshape:** the new angle needs its own data. Hand it back to `yt-vidiq-research` for a second pass on the new angle only (new keywords, competitor searches and title scores), then analyse again and compare the original angle with the new one side by side.

## Step 4: Write it up

Default: append a dated section `## ANALYSIS [YYYY-MM-DD]` to the brief the data came from, so data and reading stay together. Use a separate file `VidIQ_Analysis_<Topic>_<YYYY-MM-DD>.md` when the analysis draws on several briefs or on screenshots only. Never overwrite earlier analysis; add a new dated section.

```markdown
## ANALYSIS [YYYY-MM-DD]: [topic]
**Data used:** [files and pull dates] | **Stale or missing:** [list]

### Verdict
[go / reshape / drop, in 2 to 3 sentences]

### What the numbers say
- Demand: [reading]
- Competition: [strongest precedent, HK/TW landscape, open angle]
- Momentum: [spiky or sustained, decay between pulls]
- Titles: [which framing wins and by how much]

### Channel fit
[traffic route, likely view band, breakout pattern, format history]

### Decision
[angle, title direction, timing, Shorts]

### Next step
[second pass with yt-vidiq-research / ready for yt-video-story-builder]
```

## Step 5: Save and hand off (final task on every run)

1. Save the file in the local folder above with device_bash. Never save it anywhere else.
2. Say which next step the analysis points to (`yt-vidiq-research` second pass, or `yt-video-story-builder`).
3. Last item on the task list, every time: give Jansen clickable links to the output file AND its containing folder on his local drive, for example:
   - [VidIQ_Research_<Topic>_<date>.md](computer:///Users/tsanchulu/Documents/Cowork/01_Active%20Projects/Jansen%20YT%20Channel/VidIQ_Research_<Topic>_<date>.md)
   - [Jansen YT Channel folder](computer:///Users/tsanchulu/Documents/Cowork/01_Active%20Projects/Jansen%20YT%20Channel/)