---
name: "calendar-month-generator"
description: "Generate a verified monthly content calendar for HK × TW × UK markets. Use this skill whenever Jansen asks to generate a monthly calendar, add dates to the master XLSX, produce a LinkedIn content calendar, or create FB/IG copy for a monthly content round-up. The skill enforces mandatory web-search verification for every date before it is added — no date enters the calendar from memory alone."
---

# Monthly Content Calendar Generator
## HK × TW × UK Edition — Jansen Lu

This skill governs the full workflow for producing a monthly content calendar: researching dates, verifying every single one against authoritative sources, updating the master XLSX, generating the LinkedIn calendar, and writing FB/IG promotional copy.

**Why verification is mandatory**: Past errors (粵語日 placed on wrong month; Buddha's Birthday placed in wrong month) happened because dates were pulled from training memory without live checking. Training data can be wrong, and lunar-calendar dates shift every year. This skill exists to prevent that from happening again.

---

## Step 1 — Compile the candidate date list

Start by listing all candidate dates for the target month across three categories:

1. **Government-gazetted public holidays** (HK, TW, UK)
2. **UN / WHO / UNESCO global observances** with fixed calendar dates
3. **Cultural, community, or commercial days** (everything else)

Use training knowledge only to know *what to look for* — not as the final source of truth on *when*.

---

## Step 2 — Verify every date (no exceptions)

Trusted sources by market and category:

### Hong Kong Public Holidays
**Primary**: https://www.gov.hk/en/about/abouthk/holiday/[year].htm — official gazetted list, includes substitution rules.
**Secondary cross-check**: https://publicholidays.hk | https://www.timeanddate.com/holidays/hong-kong/
Lunar calendar holidays (Buddha's Birthday, Tuen Ng, Mid-Autumn, Chung Yeung) shift every year — always look up the specific year.

### Taiwan Public Holidays
**Primary**: https://www.timeanddate.com/holidays/taiwan/[year]
**Cross-check**: https://www.officeholidays.com/countries/taiwan/[year]
TW observes holidays that differ from HK (e.g., Children's Day April 4 is a TW public holiday; Youth Day May 4 is a TW observance but not a public holiday).

### United Kingdom Bank Holidays
**Primary**: https://www.gov.uk/bank-holidays — England, Scotland, and Wales have some differences. Spring Bank Holiday date can occasionally move (e.g. Jubilee years) — always verify.

### UN / WHO / UNESCO Global Observances
- UN: https://www.un.org/en/observances/
- WHO: https://www.who.int/campaigns/
- UNESCO: https://en.unesco.org/commemorations/
- WIPO (IP Day): https://www.wipo.int/ip-outreach/en/ipday/
- ITU (telecoms/digital): https://www.itu.int/
These have fixed dates that don't change year to year, but confirm if any uncertainty exists.

### Cultural / Community Days — Verification Protocol
1. Search first: WebSearch the observance name + "date"
2. Require a reliable source: Wikipedia, reputable news outlet, or the organising body's official site
3. Cross-check: a single obscure source = treat as unverified
4. When in doubt, leave it out

**Known past errors to avoid repeating:**
- 粵語日 (Cantonese Language Day): correct date is **July 25**, not April 26.
- Buddha's Birthday (HK): follows lunar calendar, shifts yearly. In 2026 it fell on May 24, public holiday May 25 — never assume April 7 or reuse a prior year's date.

Apply the three-tier verification rule:

### Tier 1 — Public holidays (HIGHEST RISK)
Always WebSearch the official government source for the exact year. Lunar holidays shift by days or weeks each year.

### Tier 2 — UN / WHO / UNESCO global observances (LOWER RISK)
Fixed calendar dates. Spot-check via UN.org/WHO.int is sufficient. Flag any observance you're not 100% certain of as Tier 3.

### Tier 3 — Cultural / community / commercial days (HIGHEST RISK)
Not gazetted by government or listed by a UN agency. Mandatory WebSearch. Do not add without a live search result confirming the date and observance. If no clear, reliable source: **do not add the date**.

---

## Step 3 — Build the verified source log

Before updating any file, produce a verification table:

| Date | Observance | Market | Tier | Source URL | Confirmed? |
|------|-----------|--------|------|-----------|-----------|
| May 1 | Labour Day | HK + TW | 1 | gov.hk/... | ✅ |
| May 25 | Buddha's Birthday (observed) | HK | 1 | gov.hk/... | ✅ |
| May 3 | World Press Freedom Day | All | 2 | un.org/... | ✅ |

Present this table to Jansen and wait for confirmation before proceeding to Step 4. Flag any dates where a reliable source could not be found.

**Note for automated runs**: In scheduled/unattended runs, skip waiting for confirmation — proceed directly to Step 4 after building the log and note any flagged dates in the run output.

---

## Step 4 — Update the master XLSX

File path: search for `**/2026_calendar_master.xlsx` (or the current year's equivalent) under the Cowork mount if the session ID has changed.

Columns: `Month | Date | Day Name | English Name | Chinese Name | Type | HK Holiday | TW Holiday | Marketing Notes | UK Holiday`

Rules:
- `Type` values: `Public Holiday`, `Religious Holiday`, `Traditional Holiday`, `Solar Term`, `Global Observance`, `Cultural Event`
- `HK Holiday` / `TW Holiday` / `UK Holiday`: use `Yes` (or `Yes (Observed [date])` for substituted public holidays), otherwise `No`
- One row per observance. If two observances fall on the same date, add two rows
- When correcting a previous error, also check whether the error propagated into the LinkedIn calendar .txt or any FB/IG copy and fix those too
- Always back up the master file before writing (e.g. copy to `[filename].backup_YYYYMMDD.xlsx`)

---

## Step 5 — Generate the LinkedIn Content Calendar

File naming: `[YYYY]-[MM]_linkedin_content_calendar.txt`

**Language: English**

**Format: carousel copy (5 slides, plain text), followed by a LinkedIn caption.**

Write slide-by-slide copy only. No deep narrative sections (no WHY IT MATTERS / CONTENT ANGLES headers as standalone blocks beyond what's specified below). Keep each slide tight and paste-ready.

### Slide structure:

- **Slide 1 — Cover**: Month + year, markets (🇭🇰 Hong Kong × 🇹🇼 Taiwan × 🇬🇧 England), total date count, and a short tagline stating the benefit (e.g. "14 dates, organised for you — plan ahead with confidence"). Do NOT write condescending lines implying other brands are ignorant or unprepared. Do NOT include process-facing copy like "all verified" — that is an internal task, not a reader benefit.
- **Slide 2 — Key Advertiser Date 01**: Feature the first most important date for advertisers. Date, name, markets, 2–3 line strategic insight, best timing window, 3–4 content angle chips
- **Slide 3 — Key Advertiser Date 02**: Same format for the second most important advertiser date
- **Slide 4 — Full Calendar**: Plain listing of all verified dates. England public holidays clearly marked — England has its own bank holiday schedule
- **Slide 5 — Closing**: 3–4 line closing thought. End with: `@jansenlu · Digital Marketing Consultant`

### LinkedIn caption:
- English, 3–4 short paragraphs
- Surface the key advertiser insight for both featured dates
- Call out England bank holidays if relevant for UK-facing campaigns
- End with swipe CTA + hashtags
- **No "comment to get" CTAs of any kind**

---

## Step 6 — Write FB & IG promotional copy (Traditional Chinese)

File naming: `[YYYY]-[MM]_fb_ig_copy.md`

**Language: Traditional Chinese** (lean Hong Kong, no Cantonese)

**Markets: HK and TW only. Do NOT include England/UK dates in FB & IG copy.**

**Format: carousel copy (5 slides, plain text). FB and IG share the exact same slides. Two separate captions follow.**

Write slide-by-slide copy only. No prose posts.

### Slide structure (FB & IG shared):

- **Slide 1 — Cover**: Month + year in Chinese, HK and TW flag emojis, total date count, and a short tagline stating the benefit to the marketer (e.g. "14個內容日期，一次整理好。幫你提前規劃，從容部署。"). Do NOT write condescending lines implying other brands don't know the dates. Do NOT include process-facing copy like "全部驗證" — that is an internal task, not a reader benefit.
- **Slide 2 — 廣告主重點日期 01**: Feature the first most important advertiser date for HK/TW audience. Date, Chinese name, markets, 2–3 line strategic insight in Chinese, best timing window, 3–4 content angle chips
- **Slide 3 — 廣告主重點日期 02**: Same format for the second most important date
- **Slide 4 — 完整日曆**: Plain listing of all HK/TW-relevant verified dates in Chinese. England-only holidays omitted
- **Slide 5 — Closing**: 3–4 line closing thought in Chinese. End with: `@janstechblog · 數位行銷顧問`

### IG caption:
- Punchy, one thought per line, minimal emoji
- 6–10 lines total
- Swipe CTA at end, hashtags on last line
- **No "comment to get" CTAs of any kind**

### FB caption:
- Slightly longer than IG, expand briefly on both featured dates with key advertiser insight
- Conversational close, swipe CTA, hashtags
- **No "comment to get" CTAs of any kind**

**Hard gate before finalizing any Chinese draft**: scan specifically for Cantonese written particles/vernacular and rewrite any that appear — 嘅(→的), 冇(→沒有), 俾(→給), 佢/佢哋(→他/他們), 哋(→們), 咁(→那麼/這樣), 喺(→在), 唔(→不), 睇(→看), 諗(→想/認為), 咩(→什麼), 啲(→一些/的), 嘢(→東西), 呢個/呢啲(→這個/這些). This is a hard gate, not a style suggestion.

---

## Step 7 — Update the Notion task tracker

Search the Tasks database for the `monthly-calendar-generator` (or `linkedin-calendar`) entry and update:
- `Status` → `Complete`
- `Last Run` → today's date
- `Next Run` → first Friday of the following month
- `Notes` → brief summary of what was done this run (dates added, corrections made, files updated)

---

## Handle reference

| Platform | Closing slide handle |
|----------|---------------------|
| FB & IG  | @janstechblog       |
| LinkedIn | @jansenlu           |

