# Sending the prompts to an image tool

The skill supports two tools: Codex and Muse. Read only the section for the one Jansen picked. Every tool gets the same prompts from `prompt-template.md`. What changes is how they are sent, what it costs and where the files land.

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

1. Check that Muse is reachable: `muse-cli status`. An `auth error` means the login expired (see the `muse-cli` skill). A gateway or WebSocket error means the Muse agent is offline: tell Jansen and offer Codex instead of retrying in a loop.
2. Write each poster's prompt to its own file in the scratchpad, then send one message per poster, in order, waiting for each:
   ```bash
   muse-cli send "$(cat /path/to/p1.txt)" --wait 300 --download /path/to/output-folder
   ```
   Start each prompt file with one line before the poster prompt: `Generate exactly one image from the prompt below. Use it as written; do not rewrite it, add text, or ask questions.`
3. If a reply arrives with no image, run `muse-cli files --limit 5` to see whether the agent made one late. Download it with `muse-cli download <seq> -o DIR` instead of sending again.
4. Rename the downloads to the `01-<sign>-<role>.png` scheme.

Muse decides which image model it uses, so its Chinese text may be weaker than Codex's. Check closely in stage 4.
