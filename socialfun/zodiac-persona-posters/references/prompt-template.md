# Poster prompt template

This structure produced four posters on the first try with every Chinese character correct (Codex, December 2026). Keep its parts. They each do a job:
- **Plain off-white backdrop and studio light** keep the labels readable and make the batch look like one series.
- **Arrows tied to named props** make the jokes land and stop the model from scattering arrows at random.
- **"never overlapping"** keeps the text off the character.
- **The final sentence about exact characters** noticeably improves Chinese text rendering.

## Template

Fill each `{...}`. Write every prompt in full; don't refer to another prompt ("same as above").

```
Portrait 4:5 poster. Realistic studio photo of {ethnicity, gender, age} {role description, e.g. "a perfectionist social media manager"}, full body, {pose and expression}. {Outfit}. {Props, one per label, each concrete and visible}. Plain off-white seamless backdrop, soft even studio light, sharp and clean. Poster text in Traditional Chinese: at the top a small line "用偏見畫" and below it a large bold black title "{X座}{role}". Five short labels in red brush handwriting, each with a thin red hand-drawn arrow pointing at a relevant part of {her/him/them} or {her/his/their} props, placed around {her/him/them} in the white space, never overlapping {her/his/their} body or each other: "{label 1}" (arrow to {prop 1}), "{label 2}" (arrow to {prop 2}), "{label 3}" (arrow to {prop 3}), "{label 4}" (arrow to {prop 4}), "{label 5}" (arrow to {prop 5}). Bottom right small grey footer text: "※ 純屬偏見，說中不負責". Every Chinese character must be exactly as written, correct and legible.
```

## Notes

- **Text on props:** text printed on a prop (a notebook labelled 「對手數據」, a trophy engraved 「爆文」) also renders well. Keep it to 2 to 4 characters.
- **Prop count:** keep each pose simple enough to hold five props. More than about seven props gets cluttered.
- **Aspect ratio:** if the tool has an aspect-ratio setting, set it there as well as in the prompt; see `image-tools.md`.
