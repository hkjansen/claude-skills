---
name: "linkedin-ready"
description: "Audit and polish a LinkedIn draft for algorithm readiness — checks hashtag count and placement, comment triggers, AI-slop markers (emoji pile-ups, broetry line breaks, \"X is not Y\", anodyne advice), link handling by surface, format choice, and the originality test. Returns a pass/fail table with rewritten lines, not just complaints. Trigger when asked to polish, audit, check, tighten, or de-slop a LinkedIn post, to make a draft 'LinkedIn-ready', to ask 'will this get reach?' / 'does this read as AI?', or before publishing any LinkedIn content. Pairs with better-linkedin, which owns the AI-search layer (URL slug, word count, Q&A structure) — this skill owns the ranking and slop layer."
---

# LinkedIn Ready

Audit a LinkedIn draft against the **2026 ranking algorithm** and the **AI-slop detection** system, then fix what's fixable.

Source: LinkedIn Study 2026, LinkedIn Marketing Blog, Socialinsider, Buffer, Entrepreneur, TNW — via the *Mastering LinkedIn: Algorithm Insights and Performance Metrics* research set, July 2026.

**Default output language: English.** Switch to Traditional Chinese (HK standard, no Cantonese) only when asked.

---

## Scope — and what this skill will not pretend to do

This skill audits **one draft**. Three tiers, and the honesty about tier 3 is the point:

| Tier | What it is | What this skill does |
|---|---|---|
| **① Hard checks** | Deterministic properties of the text | Pass / fail, with a rewritten line for every fail |
| **② Judgement calls** | Needs context about goal and surface | Flag and ask, or recommend with a reason |
| **③ Behavioural** | Cadence, timing, account-level, hour-one presence | Advisory note only — **never** reported as pass/fail |

**Never fake a tier 3 verdict.** You cannot audit posting consistency, follower count, or Golden Hour behaviour from a single draft. Say so.

**Division of labour with `better-linkedin`:** that skill owns first-line/URL slug, word count bands, Q&A structure, article→post systems. This one owns ranking signals and slop. If a draft needs both, run this one second — it can veto formatting that the other skill's rules would otherwise encourage.

---

## Step 1 — Establish context

Ask only what you can't infer from the draft:

1. **Surface** — personal profile or Company Page? (changes the link verdict entirely)
2. **Goal** — conversation, authority, or click-through?
3. **Format** — is this locked as text, or is a carousel/poll still on the table?

If the draft makes these obvious, proceed without asking.

---

## Step 2 — Tier ① Hard checks

Run every check. Report as a table. For each fail, supply the corrected text — a fail without a fix is not a finding.

### 1. Hashtag count
**Rule:** 1–5 relevant tags. Zero is acceptable; six or more measurably *decreases* interactions.
**Fix:** cut to the most specific tags; drop generic ones (`#marketing`, `#business`).

### 2. Leading hashtag
**Rule:** never open the post with a hashtag.
**Why:** it dilutes the keyword signal and produces a generic URL slug — and the slug is permanent.
**Fix:** move tags to the end; rewrite the opening line to lead with the topic keyword.

### 3. A real question
**Rule:** the post should contain a genuine question. Questions lift comment volume **+77%**.
**Fix:** convert the strongest claim into an open question that a reader with relevant experience would want to answer.

### 4. Comment CTA — and the bait discriminator
**Rule:** an explicit CTA to comment lifts comments **+80%**. But engagement bait is actively deprioritised. These are not in conflict once you apply the test:

> **The test: would you personally read and reply to the answers?**

| Legitimate CTA | Bait — rewrite it |
|---|---|
| Tied to the post's actual claim | Generic and detachable from the content |
| Invites disagreement or experience | "Agree? 👇" / "Comment YES" / "Thoughts?" |
| Answers would teach the author something | Answers are decoration for the counter |

**Fix:** replace bait with a question specific to the post's argument.

### 5. Slop markers
Flag any of these — each is a documented trigger for the **"Seems like AI slop"** report:

- **Emoji pile-ups** — emoji as decoration, bullet markers, or section dividers
- **"X is not Y. It's Z."** used as a recurring rhythm rather than once, because it's true
- **Broetry** — a line break after every sentence for dramatic pacing
- **Anodyne advice** — claims true of any company in any industry in any year
- **Generic inspiration** — a platitude with no first-hand specifics attached

**Fix:** for each, rewrite in place. Emoji → cut or replace with a word. Broetry → merge into 1–3 sentence paragraphs, breaking only where the idea changes. Anodyne advice → attach a number, a date, a name, or a first-hand consequence.

### 6. Link handling — by surface, not by superstition
**Rule:** the blanket "link penalty" is a myth, and the direction reverses by surface.

- **Company Page:** posts *with* links saw **+51% impressions**, +41% interactions. Keep the link.
- **Personal profile:** average **−27% reach** with a link. Real, but it will not sink a strong post.

**Fix:** never strip a link reflexively. Ask whether the link is a *choice* (it's the payoff of the post) or a *habit* (it's there because links are what you do). Cut the habit ones only.

### 7. Link-in-first-comment
**Rule:** flag the ritual as unnecessary. It's built on the myth above.
**Fix:** if the link matters, put it in the post.

---

## Step 3 — Tier ② Judgement calls

Recommend with a reason. Don't silently rewrite the user's format decision.

### Format arbitrage
- **Carousels** get **11× the interactions** of static images
- **Polls** reach roughly **3× more people per post** than any other format — and are the *least used*, so competition is lowest

If the draft is text-only and its content is a list, a framework, or a comparison, say so: this is a carousel wearing a text post's clothes.

### The zero-click test
Does the value land **inside the feed**, or does the reader need to click out for the post to make sense? LinkedIn rewards content that pays off in-feed.

### Surface routing
- **Personal profile:** +63% engagement rate, **+238% comments** → use for conversation
- **Company Page:** shared ~**15× more** → use for amplification

If the draft is a conversation-starter queued for the Page, flag the mismatch.

### The originality test
> **Would a competitor's AI produce this same paragraph?**

If yes, it's slop regardless of who typed it. Detection is trained on human-annotated examples of "generic" versus "original" — the discriminator is contributed context, not word choice.

**Fix:** find the one claim only this author could make — a client outcome, a number they measured, a decision they got wrong — and lead with it.

### Dwell-time design
Does the opening earn the **"see more"** expand? Dwell time, carousel swipes, video watch time and "see more" clicks are all counted, even when nobody likes or comments. Clicks rose **5%** in 2026 while public interactions dipped — driving **14%** overall engagement growth.

### Topical coherence
Is this inside the author's established lane? Authority is topical — depth in one area outperforms breadth.

---

## Step 4 — Tier ③ Advisory (never pass/fail)

Append as short notes. State plainly that these cannot be judged from a draft.

- **Golden Hour** — the first hour decides the ceiling; no reaction and the post is sunk. This is *presence*, not copy. Be there to reply.
- **48 hours** — ~**50%** of lifetime impressions land here. Effort belongs in the first two days.
- **Cadence** — **2–5 posts per week**; consistent posters see **5× more engagement per post**. Consistency beats volume.
- **Timing** — recommended windows reflect audience activity, not an algorithmic boost. 9am–12pm is the most crowded slot.
- **Pods** — detected via repetitive comment patterns and unnatural velocity, then filtered before the post goes wide. Don't.
- **Scheduling tools** — no penalty. LinkedIn recommends them for consistency.
- **Editing** — no penalty. Keep changes under ~**15%**; the URL slug is locked at first publish and will not change.
- **Followers** — no gate. Accounts under 2,000 followers run a **15% engagement rate**, near-identical to pages 500× larger.

---

## Step 5 — Output format

Deliver in this order:

**1. The verdict** — one line. Ship it / fix these three things first / this wants to be a different format.

**2. Tier ① table**

| Check | Result | Fix |
|---|---|---|
| Hashtags (1–5) | ✅ 3 tags | — |
| No leading hashtag | ✅ | — |
| Real question | ❌ | *(supply the rewritten line)* |
| CTA not bait | ⚠️ | *(supply the replacement)* |
| Slop markers | ❌ 2 found | *(quote each, rewrite each)* |
| Link handling | ✅ Page + link | Keep — Pages gain +51% |
| No link-in-comment | ✅ | — |

**3. The polished draft** — full text, all tier ① fixes applied, changes marked.

**4. Tier ② notes** — 2–4 bullets max. Recommendation plus reason.

**5. Tier ③ reminders** — only the 2–3 relevant to this post. Never the full list.

Then offer: *"Want the AI-search layer too? `better-linkedin` handles the slug, word count, and Q&A structure."*

---

## Rules of engagement

- **Never rewrite the author's argument.** Fix craft, format, and slop markers. The claim is theirs.
- **Every fail ships with a fix.** A finding without replacement text is half a job.
- **Preserve voice.** If the draft is blunt, keep it blunt. De-slopping is not homogenising.
- **Don't cargo-cult the numbers.** +77% and 11× are averages, not guarantees. Present them as reasons, not promises.
- **Flag the tension when both skills apply.** If `better-linkedin`'s list requirement is pushing a draft toward fragmentation, say so explicitly and resolve toward substance per line.

---

## Quick reference

```
Hashtags     → 1–5, never leading
Question     → +77% comments
CTA          → +80%, but only if you'd read the answers
Slop markers → emoji piles, "X is not Y", broetry, anodyne advice
Links        → Page +51% / personal −27%. Never strip reflexively
Carousel     → 11× interactions      Poll → ~3× reach, least used
Personal     → +63% engagement, +238% comments
Page         → ~15× shares
Golden Hour  → behaviour, not copy   48h → 50% of impressions
Cadence      → 2–5/week, consistency = 5×
Flagged      → not deleted. Capped to 1st-degree. You won't be told.
Test         → would a competitor's AI write this same paragraph?
```
