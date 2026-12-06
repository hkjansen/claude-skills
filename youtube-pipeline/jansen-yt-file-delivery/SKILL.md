---
name: "jansen-yt-file-delivery"
description: "Use whenever producing any file or content deliverable for Jansen's 'Jansen YT Channel' project — enforces saving to his local Mac folder and always giving clickable links to the file and its folder."
---

# File delivery checklist for Jansen YT Channel

This project has two hard, repeatedly-stated rules that must be followed on EVERY file or content deliverable, with no exceptions:

## 1. Save location

- Every generated file (research, drafts, story docs, any output) must be saved directly into Jansen's connected local folder on his Mac ("Jansen YT Channel" folder, currently at `/Users/tsanchulu/Documents/Cowork/01_Active Projects/Jansen YT Channel`).
- Prefer writing the file directly there via `device_bash` (e.g. a python or heredoc write) so nothing is routed through the cloud workspace's outputs folder and no chat "download" card appears.
- Never leave a deliverable only as a claude.ai Project doc, and never leave it only in the cloud sandbox's `/mnt/user-data/outputs/` — if a file must be built in the cloud workspace first (because a tool/library is only available there), always follow up by writing/committing it into the local folder before considering the task done.

## 2. Always link it

- Every response that produces or updates a file MUST end with two clickable links:
  1. A link directly to the file itself.
  2. A link to the file's containing folder.
- Because these files live on Jansen's own computer (reached via the device bridge), use `computer://` links, URL-encoding spaces as `%20`, e.g.:
  - File: `[filename.md](computer:///Users/tsanchulu/Documents/Cowork/01_Active%20Projects/Jansen%20YT%20Channel/filename.md)`
  - Folder: `[Jansen YT Channel](computer:///Users/tsanchulu/Documents/Cowork/01_Active%20Projects/Jansen%20YT%20Channel/)`
- This applies even when the file was updated in place rather than newly created, and even when only one file changed among several.
- Do this as a final self-check before sending any response that touches a file — do not rely on remembering it earlier in the turn.

## Why this exists

Jansen has flagged this exact gap repeatedly — files getting saved correctly but the response missing the links, or files routed through the cloud outputs/download flow instead of landing directly on his Mac. Treat both rules as non-negotiable, checked at the very end of every file-producing turn.