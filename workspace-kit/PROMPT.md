# Prompt to paste into Claude Code on your Mac

Copy everything in the box below into Claude Code. It works from any folder.

```text
Help me tidy my AI agent folders and set up a knowledge workspace for coding agents, using the workspace kit in my GitHub repo ogmachine/360-stack-curator (folder workspace-kit/). I'm not a developer: explain everything in plain language and keep commands out of your answers unless I ask.

1. Get the kit. If the repo is already on this Mac, update it; otherwise clone it into ~/Documents/GitHub. Use the branch that has workspace-kit/ (check the open pull requests if main doesn't have it yet).
2. Read workspace-kit/README.md, then run the read-only check:
   python3 workspace-kit/agent_workspace.py check --report ~/Documents/agent-folder-check.md
3. Walk me through the report's "What to do next" list, most important first. For each item, say what it is, why it matters for me, and what you'd do. For anything marked "Unknown", find out which plugin or app created it before suggesting anything.
4. Run the link-skills and setup commands in preview mode only (no --apply) and show me the plans. Ask me which knowledge folder to set up.
5. Change nothing until I approve each step. Never delete: move things to the Trash instead, and only after I say yes. Never show or copy the value of a key or password; tell me the file and line instead.
6. After any change, check it worked (in Claude Code, /memory and /skills) and tell me what you verified and what you didn't.
```
