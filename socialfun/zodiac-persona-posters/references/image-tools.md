# Sending the prompts to an image tool

The skill supports two tools: Codex and Muse. Read only the section for the one the user picked. Everything needed is in this file, so no other skill has to be installed. Both tools get the same prompts from `prompt-template.md`. What changes is how they are sent, what it costs and where the files land.

Rules for both tools:
- **Prompts are final.** Send them exactly as approved, and tell the tool not to rewrite or expand them, because a rewritten prompt is how labels get garbled.
- **Never resend a request to "retry".** That starts and spends a second job. Check whether the first one is still running or already produced a file before sending anything again.
- **Redo only what failed** in the stage 4 check, with the same prompt (or one targeted fix), not the whole batch.
- **Leave sign-ins to the user.** If a tool needs a login, tell the user which command to run or which page to log in to, and wait.

---

## Codex (OpenAI Codex CLI, paid from the user's ChatGPT plan)

Codex's built-in `image_gen` tool draws the posters. It uses the ChatGPT login, so no API key is needed. Each image counts against the plan's image allowance.

### 1. Check the setup

```bash
CODEX=$(command -v codex || echo /Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex)
"$CODEX" --version
"$CODEX" features list | grep '^image_generation'   # the last column should be true
```

- **No Codex at all:** the user installs it, either through the ChatGPT desktop app (Mac; it bundles the CLI at the path above) or with `npm i -g @openai/codex`. Then the user runs `codex login` to sign in with their ChatGPT account. Wait for them.
- **`image_generation` is false:** ask the user to turn it on with `"$CODEX" features enable image_generation`, or in the `[features]` section of `~/.codex/config.toml`.

### 2. Keep the cost down

Every Codex model call reloads about 26k tokens of fixed setup, whatever the prompt. Extra steps (planning, viewing files, summarising) each pay that again. So:
- **One run for the whole batch.** Never start one run per poster.
- **Low reasoning:** generation needs no thinking.
- **No extra work for Codex.** Codex only draws. Claude collects, renames and checks the files afterwards.
- **Cap of 9 images per conversation,** counting redos. If a plan would go over, ask the user which posters to cut.

### 3. Write the prompt file

Write it to a temporary folder (the scratchpad if the session has one), not into a shell `$(...)` heredoc, because an apostrophe in a prompt breaks that. Use this exact header, then one numbered prompt per poster in carousel order:

```
Use the built-in image_gen tool to generate the images below, one call per item, in order.
Use each prompt as written; do not expand or rewrite it.
Do not run shell commands, copy files, view images, or explain anything.
After the last image, reply with only: done

1. Portrait 4:5 poster. ...
2. Portrait 4:5 poster. ...
```

### 4. Run it

Run it as a background command with a long timeout (up to 10 minutes). The `< /dev/null` matters: without it, `codex exec` waits forever for input and never starts.

```bash
TMP=/path/to/temp-folder
MARK="$TMP/codex-mark"; touch "$MARK"; sleep 1
"$CODEX" exec --skip-git-repo-check -s read-only \
  -c model_reasoning_effort="low" \
  "$(cat "$TMP/codex-prompt.txt")" < /dev/null 2>&1 | tail -5
find ~/.codex/generated_images -name '*.png' -newer "$MARK" -print0 | xargs -0 ls -tr
```

- **Output:** it ends with `done` and `tokens used N`. The images are in `~/.codex/generated_images/<session-id>/`, oldest first, which matches the prompt order.
- **Timing:** about 2 to 3 minutes per poster. If the user asks whether it's working, list the new files in `~/.codex/generated_images/` and the newest file in `~/.codex/sessions/<YYYY>/<MM>/<DD>/`.
- **Stuck:** if no new session file appears within a minute, stop the run and check the `< /dev/null`.
- **Connection error:** the ChatGPT app's bundled Codex routes through a local helper that only runs while the app is open. Ask the user to open the ChatGPT app, then run again.
- **Size:** Codex returns about 1122×1402 (4:5) when the prompt says "Portrait 4:5".

---

## Muse (muse.ai personal agent, through `muse-cli`)

Each poster prompt goes to the user's Muse agent as a chat message. The agent makes the image with Muse's own model, and `muse-cli` downloads it.

### 1. Check the setup

```bash
command -v muse-cli && muse-cli status
```

- **No `muse-cli`:** install it with `uv tool install muse-cli` (or `pipx install muse-cli`). The command is `muse-cli`, not `muse`.
- **`auth error`, or no login yet:** the user logs in at https://muse.ai/ in Chrome, Brave, Arc, Edge or Firefox. Then run `muse-cli auth export`. On a Mac, macOS asks once whether to allow access to the browser's "Safe Storage" key: the user clicks **Allow**. Wait for them rather than retrying while the dialog is open. Never print the cookies file.
- **Gateway or WebSocket error:** the Muse agent is offline. Tell the user and offer Codex. Don't retry in a loop.

### 2. Send the prompts

Write each poster's prompt to its own file. Start each file with one line before the poster prompt:
`Generate exactly one image from the prompt below. Use it as written; do not rewrite it, add text, or ask questions.`

Send one message per poster, in order, waiting for each reply before sending the next:

```bash
muse-cli send "$(cat /path/to/p1.txt)" --wait 300 --download /path/to/output-folder
```

- **Reply with no image:** run `muse-cli files --limit 5` to see whether the agent made one late. Fetch it with `muse-cli download <seq> -o /path/to/output-folder` instead of sending again.
- **File names:** rename the downloads to the `01-<sign>-<role>.png` scheme.
- **Chinese text:** Muse picks its own image model, so its text may be weaker than Codex's. Check closely in stage 4.
