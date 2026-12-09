# Agent workspace kit

Coding agents such as Claude Code and Codex expect a software project: a project folder with an instruction file, a skills folder and an undo history. This kit sets your notes or knowledge folder up the same way, so those agents work there without fighting you. It also checks the agents' hidden settings folders on your Mac (`~/.claude`, `~/.agents`, `~/.codex`) for leftovers, duplicates, risky settings and exposed keys.

Nothing changes until you say so. Every command shows its plan first. Nothing is ever deleted, existing files are never overwritten, and every change is logged with how to undo it.

---

## The idea in one picture

| Agents expect… | In a software project | In your knowledge workspace (what the kit sets up) |
|---|---|---|
| A rules file to read first | `AGENTS.md` / `CLAUDE.md` describing the code | `AGENTS.md` describing your folders, with knowledge-work rules: no build or test commands, ask before moving files, keep links working. `CLAUDE.md` is one line pointing to it. |
| Reusable how-to instructions | Skills | `.agents/skills/`, which Codex reads. Claude Code reads the same skills through links in `.claude/skills/`. |
| A safety net | Git history | The same git, used only as a **local undo history**. Nothing is uploaded. |
| Guard rails | Project settings | `.claude/settings.json`: Claude can't read secret files and must ask before deleting, moving or uploading. |
| A list of what not to track | `.gitignore` | Keeps secrets, Mac clutter and big videos out of the undo history. |

And for your personal (all-folders) setup:

| Folder in your home | What it is | What the kit does |
|---|---|---|
| `~/.claude` | Claude Code's settings, skills, login and conversation history | Labels every item: yours, keep, auto-cleaned, cache, or **unknown** (added by something else). Flags risky settings and hooks. |
| `~/.agents/skills` | The shared skills folder. Codex reads it; the popular `npx skills` installer puts skills here. | Becomes the **one real home** for your personal skills. |
| `~/.claude/skills` | Where Claude Code looks for personal skills | Holds **links** to `~/.agents/skills`, so both agents see the same skill with no second copy to keep in sync. |
| `~/.codex` | Codex's settings, login and history | Labels items and checks instructions and keys. |

Why this layout: Claude Code's docs list `~/.claude/skills` and project `.claude/skills` as its skill folders, not `.agents/`. Codex reads `~/.agents/skills` and project `.agents/skills`. Both officially support linked skill folders. So the skill lives once in `.agents` and Claude Code gets a link to it.

---

## Easiest way: let Claude Code do it for you

Open Claude Code on your Mac (the desktop app's Code tab or Terminal), then paste the prompt from [`PROMPT.md`](PROMPT.md). Claude will fetch the kit, run the read-only check, explain each finding in plain language and ask before changing anything.

## Or run it yourself

Open Terminal in the `workspace-kit` folder (in Finder, right-click the folder, then **New Terminal at Folder**). Each command is safe to run as shown; nothing changes without `--apply`.

**1. Check your agent folders (read-only).** This writes a report file next to the kit:

```bash
python3 agent_workspace.py check
```

**2. Share your skills between Claude Code and Codex.** Preview first:

```bash
python3 agent_workspace.py link-skills
```

If the plan looks right, do it. `--adopt` also moves Claude-only skills into the shared folder; it keeps a backup in `~/agent-kit-backups`:

```bash
python3 agent_workspace.py link-skills --adopt --apply
```

**3. Set up a knowledge folder.** Replace the path with your notes folder; dragging the folder into Terminal types its path for you. Preview first:

```bash
python3 agent_workspace.py setup ~/Documents/Notes
```

Then:

```bash
python3 agent_workspace.py setup ~/Documents/Notes --apply
```

Then open the new `AGENTS.md` and fill in the parts marked **FILL IN**: what the folder is and how it's organised. That one file is what every agent reads.

## Check it worked

- **Claude Code:** open it in the workspace folder and type `/memory`. You should see `CLAUDE.md` and `AGENTS.md` listed. Type `/skills` to see your skills.
- **Codex:** open it in the workspace folder and type `/skills`.
- **Undo history:** ask any agent "show me the checkpoints in this folder".

---

## What the check looks for, and why

| Finding | Why it matters |
|---|---|
| Items in `~/.claude` not in the official file list | Some are Claude Code's own unlisted data; others come from plugins or other tools. Leave them unless you know what made them. |
| Personal instructions written for programming ("run the tests", "use pnpm", "commit") | These load in **every** folder, including your notes, and push agents to do developer things there. |
| Hooks that run on every event | Hooks written for code projects (git checks, linters) can fail or get in the way in a notes folder. |
| "Bypass permissions" mode or allow-everything rules | Agents can delete or change files without asking. Official docs advise this only in throwaway containers. |
| Keys or passwords typed into settings files | These files get read into conversations. The report shows **where**, never the value. |
| The same skill stored twice, broken skill links, skills missing their `SKILL.md` header | Agents load the wrong version, or skip the skill. |
| Other agents' folders (`.gemini`, `.cursor`, …) | Leftovers from tools you no longer use. |
| Memory dumps (`.heapsnapshot`) and leftover copies | Dumps can hold whole conversations and logins. |

Conversation history in `~/.claude/projects` is plain text. Claude Code deletes it after 30 days by default; you can change that with the `cleanupPeriodDays` setting. To wipe one project's history on demand, run `claude purge <folder>`. It shows what it will delete and asks first.

## What the kit will never do

- Delete anything. It tells you what to move to the Trash and leaves that to you.
- Overwrite a file that already exists.
- Touch your login files, `~/.claude.json`, plugins, or skills synced from claude.ai (`~/.claude/skills/synced`).
- Run on your whole home folder or inside an app's settings folder.
- Create an undo history inside iCloud, Dropbox, Google Drive or OneDrive unless you ask. Sync services can corrupt it. You can still use agents there.
- Upload or publish anything.

## One set of personal instructions for every agent

Claude Code reads `~/.claude/CLAUDE.md` in every folder. Codex reads `~/.codex/AGENTS.md` (see Codex's AGENTS.md guide). If you want both to follow the same personal rules:

1. Put your rules in `~/.claude/CLAUDE.md`. Keep them about you and how you like to work, not about code.
2. Ask Claude Code: "Make `~/.codex/AGENTS.md` a link to `~/.claude/CLAUDE.md`. Show me first if a file is already there." Skip this if your `CLAUDE.md` uses `@` imports, because Codex doesn't expand them.

Keep the real file in `~/.claude`: the Claude desktop app's Cowork mode skips a `~/.claude/CLAUDE.md` that is itself a link.

## Words used here

- **Dotfolder**: a folder whose name starts with a dot, such as `~/.claude`. macOS hides these. In Finder, press Cmd+Shift+. (period) to show them.
- **Link (symlink)**: a stand-in that points to a folder elsewhere, like an alias. Deleting a link never deletes what it points to.
- **Git / checkpoint**: git is the undo history coding agents expect. A checkpoint is a saved snapshot you can go back to. It lives in a hidden `.git` folder and stays on your Mac.
- **AGENTS.md**: an open standard instruction file that most coding agents read. **CLAUDE.md** is Claude Code's own; the kit makes it point to `AGENTS.md`.
- **Skill**: a folder with a `SKILL.md` that teaches an agent one task. Agents load it when your request matches its description.
- **Hook**: a command that runs automatically at certain moments, for example after every answer.

## Official sources

- Claude Code: [the `.claude` folder, what's safe to delete](https://code.claude.com/docs/en/claude-directory) · [CLAUDE.md and AGENTS.md](https://code.claude.com/docs/en/memory) · [skills and where they load from](https://code.claude.com/docs/en/skills) · [permission rules](https://code.claude.com/docs/en/permissions) · [settings](https://code.claude.com/docs/en/settings)
- Codex: [skills: `~/.agents/skills` and `.agents/skills`, symlinks supported](https://developers.openai.com/codex/skills) · [AGENTS.md guide](https://developers.openai.com/codex/guides/agents-md)
- [AGENTS.md open standard](https://agents.md) · [Agent Skills standard](https://agentskills.io)

Facts above were checked against these pages on 2026-12-09. Claude Code reads `AGENTS.md` directly from version 2.1.277; the one-line `CLAUDE.md` keeps older versions working.
