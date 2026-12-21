---
name: zodiac-persona-posters
description: Make a batch of 「用偏見畫星座X」 posters (星座小編, 星座媽媽, 星座老闆, any role) for Threads or IG, end to end. Picks the zodiac signs, proposes short punchy labels for each sign, waits for approval, writes the image prompts, sends them to the image tool the user chooses (Codex, Muse, Higgsfield or another connected tool), checks every Chinese character in the results, and writes the post caption. Use whenever Jansen asks for a 星座 batch, 「用偏見畫」 posters, a 星座小編 or 星座X post, a zodiac stereotype carousel, the next batch of a 星座 series, or wants to turn a trending 星座 post into his own version, even if he doesn't name the skill.
---

# Zodiac persona posters (用偏見畫星座X)

A batch is a few portrait posters, one per zodiac sign. Each poster shows one character playing a role (小編 by default) and has short red handwritten labels with arrows pointing at the props that prove each stereotype. The batch ships with a two-line caption. The format is a Threads trend, so the jokes have to be our own: never lift punchlines from someone else's post.

Work in four stages and stop for Jansen's approval after stage 2. Image generation costs credits or plan allowance, and redoing a poster is the most expensive mistake, so the content has to be settled before anything is drawn.

## Stage 1: Settle the brief

Take these from the request. Ask only for what is missing and has no default:

| Setting | Default |
|---|---|
| Role (the X in 星座X) | 小編 |
| Batch size | 4 |
| Signs Jansen requires | none |
| Label language | 正體中文書面語 (not Cantonese) |
| Aspect ratio | portrait 4:5 |
| Image tool | ask at stage 3 if not named |
| Output folder | `zodiac-<role-in-pinyin-or-english>-batch<N>/` in the working directory |

Read `series-log.md` in this skill's folder. It lists every batch made so far (role, signs, labels), so the new batch does not repeat signs or jokes within the same role. It lives with the skill because sessions often run in temporary folders that get deleted.

## Stage 2: Propose content, then wait

Fill the batch: keep the signs Jansen required, then pick the rest. Read `references/signs.md` for each sign's strongest traits and its element. Choose signs so that:
- the characters contrast; one per element (fire, earth, air, water) is a good default for a batch of 4
- each sign's trait maps cleanly onto the role's daily work, so the joke lands with people who do that job
- the cast mixes genders and looks, so the carousel doesn't look like four copies of one person

For each sign, propose:
- **Persona**: a 3 to 6 character nickname (e.g. 人肉校對機, 暗中監察員)
- **Five labels**: each 4 to 12 characters. Jansen rejected the first draft of the original batch as too wordy, so cut every label to its punchline. Good shapes: 「X？Y」, 「X＝Y」, a contrast 「稱讚秒回，批評已讀」, or a quote with an aside 「「不看數據」（一天看二十次）」.
- **Look and props**: outfit, pose and expression, plus one prop per label, because each arrow has to point at something that proves the joke.

Then propose:
- the **caption**: two lines, a title line with one emoji and a question that invites comments, e.g. 「用偏見畫星座小編 📱」 / 「你公司的小編是哪一種？👇」
- the **footer** printed on every poster: 「※ 純屬偏見，說中不負責」

Present it as one block per sign and ask whether to approve, swap a sign or reword. Revise until Jansen approves. Do not write prompts or call any image tool before that.

## Stage 3: Write prompts and generate

1. Write one prompt per poster from `references/prompt-template.md`. Copy the approved labels character for character, including full-width punctuation (？＝「」（）). Write each prompt in full, because the image tool sees each prompt on its own.
2. If Jansen has not named a tool, ask which one: Codex, Muse, Higgsfield, or another image tool connected in this session.
3. Read the matching section of `references/image-tools.md` and follow it. It covers cost checks, batching, and where the files land.
4. While images render (often 2 to 3 minutes each), tell Jansen how far along it is when he asks, rather than going quiet.

## Stage 4: Check, deliver, log

1. Open every image and compare each label, the title and the footer against the approved text, character by character. Also check that each arrow points at the right prop and that no text overlaps the character.
2. Redo only the posters that fail, and say exactly what was wrong. A redo counts against the tool's image cap.
3. Copy the finals into the output folder as `01-<sign>-<role>.png`, `02-...`, in carousel order, and send them to Jansen with `SendUserFile` (display: render).
4. Give the caption ready to paste, and remind Jansen to turn on Threads' "AI content" label.
5. Append this batch to `series-log.md` in this skill's folder: date, role, signs, persona names, labels and the image tool used. That lets the next batch avoid repeats and lets the caption tease the next batch.
6. If the output folder is a temporary session folder, tell Jansen the posters will be deleted along with the session unless he moves them.

## Example (the batch that defined this skill)

Role 小編, required sign 水瓶座, picked 處女、獅子、天蠍 (one per element):

**♍ 處女座小編**: 人肉校對機
- 發文前檢查十次
- 錯字？半夜也要改
- 全形半形不准混用
- 「隨便發」＝交三個版本
- 對齊線開到最大

Look: neat white shirt, red pen behind her ear, magnifying glass, ruler, a ticked checklist, three phones previewing the same post.
