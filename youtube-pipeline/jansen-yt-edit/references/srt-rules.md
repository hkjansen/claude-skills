# SRT cleanup rules

StreamYard gives an SRT of Jansen's Cantonese speech. The captions viewers see are Standard Written
Chinese (書面語) in Traditional characters. The clean SRT is what every later step reads, so it is
cleaned once, signed off by Jansen, then frozen.

Tool: `scripts/srt_tools.py` (needs `uv run -q --with jieba --with opencc-python-reimplemented python -W ignore`).

## Steps
1. **Glossary** (`<video folder>/glossary.txt`): product and model names, people, and known ASR
   mishears as `wrong => right` (e.g. `5分色Show => 5.6 Sol High`). Plain lines are words that must
   never be split (`社交媒體`, `GrokBot`). Start from the previous video's glossary.
2. **Rewrite to 書面語** cue by cue, keeping his meaning and order (他 not 佢, 的 not 嘅, 不 not 唔,
   在 not 喺, 看 not 睇, 這個 not 呢個, 沒有 not 冇, 什麼 not 咩, 東西 not 嘢, 了 not 咗). For a
   multi-cue edit keep the fixes in a script (`tools/clean_srt.py` dict of cue number → text, as in
   GrokBot) so they can be re-applied and reviewed.
3. **Mechanical clean**: `srt_tools.py clean in.srt out.srt --glossary glossary.txt`
   - strips trailing ，/。 at line ends
   - merges connector-only cues (原來/所以/因為/然後/但是/其實 …) into the next cue
   - applies glossary replacements
4. **Long cues**: split at commas or at safe points (`split_cue`), time shared by width. `|` in the
   text forces a break. Strip every `|` before the SRT is delivered.
5. **Latin spacing**: one space between CJK and Latin words (`Claude 的門檻`, `Test 1`).
6. **Check**: `srt_tools.py check out.srt --glossary glossary.txt` and fix every line it reports:
   - **CANTONESE**: hard gate; zero hits before showing Jansen.
   - **WORD-SPLIT**: a 詞語 broken across two cues or across a line break, e.g. 「活」 at the end of
     one line and 「動」 at the start of the next. Move the whole word to one side. The tool prints
     both options; choose by context:
     - the word belongs with the phrase it modifies or completes (「每個人」 stays together and goes
       with 「一看就知道」 only if the first line still reads on its own)
     - each line should read as a natural unit on its own, ideally ending at a clause boundary
     - then balance line lengths (neither line over the width limit)
     - if moving the word would push a cue too wide, re-split the pair at a punctuation point instead
     - re-time the boundary when a word moves cues: the moved characters take their share of time
       (measure from the audio with `snap_cuts.py` if it matters)
     - the word label is the segmenter's guess and can be off (「時至」 in 「9|時至」); what matters is
       that the break falls mid-phrase. If the flagged break is actually fine, leave it.
   - **TOO-WIDE**, **END-PUNCT**, **CONNECTOR**: fix as above.
7. **Sign-off**: show Jansen the clean SRT plus a short change list (what you rewrote, what you were
   unsure of). After he confirms, back it up (`*.bak-<date>`) and treat it as read-only. Builds read
   it; nothing regenerates it. If he edits it by hand, his file is the source.

## Burned-in captions
Wrapping at render time follows the same rule: the build wraps with `srt_tools.wrap()` (imports from
the skill's scripts folder), never by CSS auto-wrap, so a word is never split on screen either.

## Final SRT for YouTube
Map the clean SRT onto the output timeline (`EDL.t()`), drop cues inside cut stretches, apply
`CAP_RETIME` fixes, and write `<Video> - final.srt`. Run `check` on it once more.
