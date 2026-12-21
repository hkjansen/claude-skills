# Sending the prompts to an image tool

Read only the section for the tool Jansen picked. Every tool gets the same prompts from `prompt-template.md`. What changes is how they are sent, what it costs and where the files land.

Rules for every tool:
- **Prompts are final.** Send them exactly as approved, and tell the tool not to rewrite or expand them, because a rewritten prompt is how labels get garbled.
- **Confirm the price first** whenever the tool has one. Generation spends Jansen's credits or plan allowance.
- **Never resend a request to "retry".** On most tools that starts and charges a second job. Check whether the first one is still running before sending anything again.
- **Redo only what failed** in the stage 4 check, with the same prompt (or one targeted fix), not the whole batch.

---

## Codex (ChatGPT plan, no API key)

Load and follow the `codex-imagegen` skill: it holds the command, the cost rules and the 9-images-per-session cap. For this skill:
- **One run:** put all posters in a single `codex exec` run, numbered in carousel order. The files come back oldest first, in prompt order.
- **Prompt file:** write the prompt file to the scratchpad, start the run in the background with `< /dev/null`, and wait for the task to finish rather than polling.
- **Timing:** about 2 to 3 minutes per poster. If Jansen asks whether it's working, list the new files in `~/.codex/generated_images/` and the newest session log.
- **Size:** Codex returns roughly 1122×1402 (4:5) when the prompt says "Portrait 4:5".

---

## Muse (muse.ai personal agent, through `muse-cli`)

Load the `muse-cli` skill if the CLI is not installed or `muse-cli status` fails. Then:

1. Check that auth works: `muse-cli status`.
2. Write each poster's prompt to its own file in the scratchpad, then send one message per poster, in order, waiting for each:
   ```bash
   muse-cli send "$(cat /path/to/p1.txt)" --wait 300 --download /path/to/output-folder
   ```
   Start each prompt file with one line before the poster prompt: `Generate exactly one image from the prompt below. Use it as written; do not rewrite it, add text, or ask questions.`
3. If a reply arrives with no image, run `muse-cli files --limit 5` to see whether the agent made one late. Download it with `muse-cli download <seq> -o DIR` instead of sending again.
4. Rename the downloads to the `01-<sign>-<role>.png` scheme.

Muse decides which image model it uses, so its Chinese text may be weaker than Codex's. Check closely in stage 4.

---

## Higgsfield (MCP connector, spends Higgsfield credits)

The tools are deferred. Load them with ToolSearch (for example `higgsfield generate_image`, `estimate_image_cost`, `jobs_wait`), then:

1. **Quote first.** Call `estimate_image_cost` with the same `params` you will generate with, for the whole batch. Tell Jansen the total credits and wait for a yes.
2. **Generate.** Use `generate_image_batch` for the posters (independent prompts), or `generate_image` once per poster if the batch tool is not offered. Pass:
   - `model`: `auto`, unless Jansen names one. For Chinese text, a model the catalog describes as strong at rendered text is a better choice; say which you picked.
   - `use_case`: `ads_social`
   - `aspect_ratio`: `4:5` if the model accepts it, else `3:4` (tell Jansen)
   - `count`: 1
   - `folder_id`: follow the connector's own instructions (check `get_preferences` before the first generation)
3. Wait with `jobs_wait` (short timeouts). Then download each finished image's URL into the output folder with `curl -L -o`.

If the connector refuses a free-trial or credit option, report what it said and let Jansen decide. Don't switch balances on your own.

---

## Other connected tools

Any other image tool in the session works the same way. Load its schema, price it if it can, send the prompts unchanged, set portrait 4:5 (or the nearest portrait size), and download the results. Two that are often connected:
- **ElevenLabs `creative_generate_image`:** pick `gpt-image-2` (its guide lists it for rendered text). Call with `estimate_only: true` first, because several images need a confirmed price.
- **Gamma `generate_image`:** `type: "photo"`, `sizePreset: "social-portrait"`. Poll `get_image_generation_status` and don't call generate again.

**VidIQ is excluded** unless Jansen explicitly says to use it in the current conversation (his global rule). If it would help, ask first.
