# Where the rules come from

Source: frame-by-frame and transcript study of The Diary Of A CEO's Instagram reels (9 reels + 1
carousel, posted 15–27 Nov 2026), with plays, likes and comments from 7 Dec 2026 and a 30-day
inventory of 77 reels (median 605K plays). Analysis done in Dec 2026 for Jansen.

## The sample (in play-rank order)

| Rank | Guest | Template | Length | Plays | Comment rate | Cuts / 10 s (middle) | Topics |
|---|---|---|---|---|---|---|---|
| 1 | Ryan Montgomery | B | 121 s | 9.6M | 0.70 % | 7.2 | 3 |
| 2 | Esther Perel | A | 44 s | 7.3M | 0.13 % | 1.7 | 1 |
| 3 | John Kiriakou | A | 101 s | 2.4M | 0.07 % | 4.7 | 1 |
| 4 | Ryan Montgomery | A | 90 s | 2.4M | 0.04 % | 3.4 | 1 |
| 5 | Steve Eisman | A | 40 s | 1.8M | 0.07 % | 3.5 | 1 |
| 6 | Kiriakou & Roza | B | 94 s | 1.7M | 0.24 % | 6.3 | 3 |
| 7 | Bernie Sanders | B | 107 s | 1.2M | 0.32 % | 8.2 | 4 |
| 8 | Neil deGrasse Tyson | A | 75 s | 1.1M | 0.15 % | 1.6 | 1 |
| 9 | Katt Williams | A | 35 s | 987K | 0.04 % | 1.4 | 1 |

Cuts per 10 s were measured with ffmpeg scene detection (threshold 0.12); graphics transitions and
big caption changes also count, so compare relatively.

## How strong each rule is

**Strong (consistent across the sample, keep unless the material can't):**
- 0 s first word; title card from frame 0 (8/9); credential tag within 3 s
- Topic count separates the templates completely (A = 1, B = 3–4)
- Middle cut density separates them completely (A ≤ 4.7, B ≥ 6.3 per 10 s)
- B ends on a cut-off question with an end card; A ends on a conclusion
- Host captions in a separate colour when there are two speakers

**Tendencies (overlap, bend when needed):**
- Length (A 35–101 s, B 94–121 s); B is longer because it stitches topics
- Payoff position (A in the first half; B anywhere)
- B opens with the guest, never the host's question

**Hypotheses (correlations in 9 clips, mixed with topic effects, test them):**
- B's comment rate (0.24–0.70 %) vs A's (0.04–0.15 %) is linked to first-line caption CTA + cliffhanger
  + end card together (Spearman ρ: topics vs comment rate 0.81, cut density 0.66)
- No feature predicted plays (all ρ < 0.45): reach seems to depend on the topic and guest, not the
  template. Both templates produced a top-2 clip.

## Tests worth running on Jansen's own clips

1. Caption CTA on the first line vs the second paragraph (same clip type), compare comment rate
2. A clips with and without an end card, compare reach
3. A B clip cut with 2 topics vs 4 topics, compare comment rate
4. Question opener vs claim opener, compare 3-second hold
5. Payoff in the first 10 % vs around 50 %, compare completion rate

Log results in `clip-results.md` (see SKILL.md) and update the templates when his data disagrees
with DOAC's.
