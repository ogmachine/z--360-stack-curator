#!/usr/bin/env python3
"""Agent workspace kit: check, tidy and set up folders for coding agents.

Three commands. Each one only *shows* its plan unless you add --apply.

  check         Read-only. Looks at ~/.claude, ~/.agents, ~/.codex and other
                agent folders and writes a plain-language report.
  link-skills   Shares your personal skills between Claude Code and Codex:
                one real copy in ~/.agents/skills, a link in ~/.claude/skills.
  setup FOLDER  Makes a notes/knowledge folder look like a project folder
                to coding agents (AGENTS.md, CLAUDE.md, skills folder,
                safety settings, local undo history).

Nothing is ever deleted. Existing files are never overwritten. Anything that
gets moved is kept in a dated backup folder, and every --apply run writes a
log that says how to undo it.

Needs only Python 3.9+ (comes with macOS developer tools / Homebrew).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent
TEMPLATES = KIT_DIR / "templates"
TODAY = _dt.date.today().isoformat()
STAMP = _dt.datetime.now().strftime("%Y-%m-%d-%H%M%S")

# ---------------------------------------------------------------------------
# What each item in ~/.claude is, per the official "Explore the .claude
# directory" page: https://code.claude.com/docs/en/claude-directory
# ---------------------------------------------------------------------------
YOURS = "Your setup: edit with care"
KEEP = "Keep: account or app state"
AUTO = "History: Claude Code deletes it automatically after cleanupPeriodDays"
CACHE = "Cache: safe to delete"
OTHER = "Not in the official list"

CLAUDE_ITEMS = {
    "settings.json": (YOURS, "Your personal Claude Code settings (permissions, hooks, preferences)."),
    "settings.local.json": (YOURS, "Extra personal settings."),
    "CLAUDE.md": (YOURS, "Instructions Claude reads at the start of every session, in every folder."),
    "skills": (YOURS, "Your personal skills (one folder per skill, each with a SKILL.md)."),
    "agents": (YOURS, "Your personal subagents."),
    "commands": (YOURS, "Older-style custom /commands. Skills replace these."),
    "rules": (YOURS, "Extra instruction files that load alongside CLAUDE.md."),
    "output-styles": (YOURS, "Custom response styles."),
    "workflows": (YOURS, "Scripts that coordinate many subagents."),
    "keybindings.json": (YOURS, "Your keyboard shortcuts."),
    "plugins": (KEEP, "Installed plugins. Docs say: don't delete."),
    ".credentials.json": (KEEP, "Your login. Never share or delete."),
    "agent-memory": (KEEP, "Memory kept by subagents."),
    "jobs": (KEEP, "Background session state."),
    "daemon": (KEEP, "Background session state."),
    "remote-settings.json": (KEEP, "Copy of your organization's settings. Refreshed automatically."),
    "policy-limits.json": (KEEP, "Copy of your organization's limits. Refreshed automatically."),
    "policy-limits.json.stamp.json": (KEEP, "Records which account the limits copy belongs to."),
    "history.jsonl": (KEEP, "Every prompt you've typed (for up-arrow recall). Kept until you delete it."),
    "projects": (AUTO, "Saved conversations, one folder per project. Auto memory inside is kept."),
    "file-history": (AUTO, "Before-edit copies of files, used by the rewind/undo feature."),
    "plans": (AUTO, "Plans written in plan mode."),
    "debug": (AUTO, "Debug logs."),
    "child-logs": (AUTO, "Remote Control logs."),
    "paste-cache": (AUTO, "Large pastes."),
    "image-cache": (AUTO, "Pasted images (older versions)."),
    "uploads": (AUTO, "Files attached from the app or phone."),
    "dev-mods": (AUTO, "Mods Claude wrote during sessions."),
    "session-env": (AUTO, "Per-session environment details."),
    "tasks": (AUTO, "Task lists."),
    "todos": (AUTO, "Task lists (older versions)."),
    "shell-snapshots": (AUTO, "Temporary shell state."),
    "backups": (AUTO, "Earlier copies of ~/.claude.json (newest five kept)."),
    "feedback-bundles": (AUTO, "Feedback archives."),
    "feedback": (AUTO, "Feedback drafts."),
    "cache": (CACHE, "Downloaded/cached data."),
    "statsig": (CACHE, "Feature-flag cache (older versions)."),
    "ide": (CACHE, "Editor connection lock files."),
    "mcp-needs-auth-cache.json": (CACHE, "Cache of connectors that need sign-in."),
    "stats-cache.json": (CACHE, "Usage statistics cache."),
    ".last-cleanup": (CACHE, "Records when the automatic cleanup last ran."),
}

CODEX_ITEMS = {
    "config.toml": (YOURS, "Your Codex settings."),
    "AGENTS.md": (YOURS, "Personal instructions Codex reads in every folder."),
    "AGENTS.override.md": (YOURS, "Personal instructions that replace AGENTS.md."),
    "auth.json": (KEEP, "Your Codex login. Never share or delete."),
    "sessions": ("History: saved conversations", "Saved Codex conversations (plain text)."),
    "history.jsonl": (KEEP, "Prompts you've typed into Codex."),
    "log": (CACHE, "Codex logs."),
    "skills": (YOURS, "Older place for Codex skills. Current Codex docs list ~/.agents/skills."),
}

# Other agents' home folders. Present + unused = likely leftover.
OTHER_AGENT_FOLDERS = [
    ".gemini", ".hermes", ".cursor", ".windsurf", ".continue", ".codeium",
    ".kiro", ".factory", ".qwen", ".opencode", ".config/opencode", ".roo",
    ".cline", ".amazonq", ".copilot", ".config/github-copilot", ".openhands",
    ".goose", ".config/goose", ".aider", ".crush", ".amp", ".config/amp",
]

SECRET_PATTERNS = [
    ("Anthropic API key", re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}")),
    ("OpenAI-style API key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{20,}")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("Private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Bearer token", re.compile(r"Bearer\s+[A-Za-z0-9._\-]{20,}")),
    ("Password or key typed into a setting", re.compile(
        r"(?i)[\"']?[A-Za-z0-9_\-]*(?:api[_-]?key|apikey|client[_-]?secret|secret[_-]?key|password|passwd|"
        r"access[_-]?token|auth[_-]?token|refresh[_-]?token)[\"']?\s*[:=]\s*[\"']"
        r"(?![$<{%])(?!(?:your|my|example|sample|test|dummy|fake|placeholder|changeme|xxx|\.\.\.))[^\"'\s]{12,}[\"']")),
]
GENERIC_KIND = "Password or key typed into a setting"
CONFIG_SUFFIXES = {".json", ".jsonc", ".toml", ".yaml", ".yml", ".env", ".ini", ".cfg", ".sh", ".zsh", ".bash", ""}
# Third-party code and examples: not searched (their sample keys are noise).
THIRD_PARTY_DIRS = {"site-packages", "node_modules", ".tmp", "tmp", "vendor_imports", "plugins", "examples", "tests"}

TEXT_SUFFIXES = {".json", ".jsonc", ".toml", ".yaml", ".yml", ".md", ".sh", ".py",
                 ".js", ".mjs", ".ts", ".env", ".txt", ".cfg", ".ini", ".zsh", ".bash", ""}
# Folders that hold conversation history or third-party code: sized, not searched.
SKIP_SCAN_DIRS = {"projects", "file-history", "paste-cache", "image-cache", "shell-snapshots",
                  "debug", "cache", "backups", "sessions", "log", "node_modules", ".git",
                  "marketplaces", "statsig", "uploads", "child-logs", ".trash", "todos", "tasks"}
LOGIN_FILES = {".credentials.json", "auth.json"}

DEV_PHRASES = re.compile(
    r"(?i)\b(npm|pnpm|yarn|pytest|jest|vitest|unit tests?|run (?:the )?tests|test suite|"
    r"lint(?:er|ing)?|typescript|pull requests?|open a PR|commit(?:s|ting)?|CI\b|"
    r"build (?:step|the project)|compile|refactor|codebase)\b")

BACKUP_NAME = re.compile(r"(\.bak(\b|[-._\d])|\.orig$|\.old$|~$|\.pre-| copy( \d+)?(\.[^.]+)?$|\.tmp-)", re.I)

SYNC_HINTS = ("/Library/Mobile Documents/", "/Library/CloudStorage/", "/Dropbox/", "/Google Drive/", "/OneDrive")


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
BLOCKED = []  # paths macOS or a sandbox wouldn't let us read


def _guard(path: Path, test) -> bool:
    try:
        return test()
    except PermissionError:
        if str(path) not in BLOCKED:
            BLOCKED.append(str(path))
        return False
    except OSError:
        return False


def exists(path: Path) -> bool:
    return _guard(path, lambda: path.exists() or path.is_symlink())


def is_dir(path: Path) -> bool:
    return _guard(path, path.is_dir)


def is_file(path: Path) -> bool:
    return _guard(path, path.is_file)


def blocked_paths() -> set:
    return {Path(b) for b in BLOCKED}


def is_link(path: Path) -> bool:
    return _guard(path, path.is_symlink)


def listdir(path: Path) -> list:
    out = []
    _guard(path, lambda: out.extend(path.iterdir()) or True)
    return out


def human_size(n: int) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{n} B"


def folder_size(path: Path) -> int:
    if not exists(path) or is_link(path):
        return 0
    if is_file(path):
        try:
            return path.stat().st_size
        except OSError:
            return 0
    total = 0
    for root, dirs, files in os.walk(path, followlinks=False):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


def tilde(path: Path, home: Path) -> str:
    s = str(path)
    h = str(home)
    return "~" + s[len(h):] if s == h or s.startswith(h + os.sep) else s


def sha(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return ""


def read_frontmatter(skill_md: Path) -> dict:
    try:
        text = skill_md.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    meta = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            meta[m.group(1).lower()] = m.group(2).strip().strip("\"'")
    return meta


def md_escape(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


class Plan:
    """A list of planned changes, shown in plain language, applied in order."""

    def __init__(self, title: str):
        self.title = title
        self.steps = []  # (description, callable or None, undo text)
        self.notes = []

    def add(self, description: str, action=None, undo: str = ""):
        self.steps.append((description, action, undo))

    def note(self, text: str):
        self.notes.append(text)

    def show(self) -> None:
        print(f"\n== {self.title} ==")
        if not self.steps:
            print("Nothing to change. Everything is already in place.")
        for i, (desc, _a, _u) in enumerate(self.steps, 1):
            print(f"  {i}. {desc}")
        for n in self.notes:
            print(f"  Note: {n}")

    def apply(self, log_path: Path) -> bool:
        done = []
        ok = True
        for desc, action, undo in self.steps:
            if action is None:
                continue
            try:
                action()
                done.append((desc, undo))
                print(f"  done: {desc}")
            except Exception as exc:  # report and stop: later steps may depend on this one
                print(f"  FAILED: {desc}\n    reason: {exc}\n  Stopped here. Earlier steps stay done (see log).")
                ok = False
                break
        if done:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with log_path.open("a", encoding="utf-8") as fh:
                fh.write(f"\n## {self.title}: {STAMP}\n\n")
                for desc, undo in done:
                    fh.write(f"- {desc}\n")
                    if undo:
                        fh.write(f"  - To undo: {undo}\n")
            print(f"\nLog with undo steps: {log_path}")
        return ok


# ---------------------------------------------------------------------------
# check
# ---------------------------------------------------------------------------
def classify_dir(folder: Path, table: dict) -> list:
    rows = []
    for child in sorted(listdir(folder), key=lambda p: p.name.lower()):
        name = child.name
        if name == ".DS_Store":
            continue
        cat, meaning = table.get(name, (None, None))
        if cat is None and name.endswith(".heapsnapshot"):
            cat, meaning = CACHE, "Memory dump. Holds full conversations and logins. Delete it."
        if cat is None and name.endswith(".lock"):
            cat, meaning = CACHE, "Lock file."
        if cat is None:
            cat, meaning = OTHER, ("Not in the official list of files. It may be the app's own unlisted data, "
                                   "or added by a plugin, another tool or by hand. Leave it until you know what made it.")
        if cat == OTHER and BACKUP_NAME.search(name):
            cat, meaning = "Leftover copy", "A backup or old copy of another file. Check it, then move it to the Trash if you don't need it."
        rows.append((name + ("/" if is_dir(child) and not is_link(child) else ""), cat, meaning, folder_size(child)))
    return rows


def find_skills(home: Path) -> list:
    """Every skill folder in the personal skill locations."""
    locations = [
        ("Claude Code", home / ".claude" / "skills"),
        ("Shared (~/.agents)", home / ".agents" / "skills"),
        ("Codex (old place)", home / ".codex" / "skills"),
    ]
    found = []
    for label, base in locations:
        if not is_dir(base):
            continue
        for entry in sorted(listdir(base), key=lambda p: p.name.lower()):
            if entry.name.startswith(".") or entry.name == "synced" and label == "Claude Code":
                continue
            if not (is_dir(entry) or is_link(entry)):
                continue
            info = {"where": label, "path": entry, "folder": entry.name,
                    "is_link": is_link(entry), "broken": False, "problems": []}
            if is_link(entry) and not _guard(entry, entry.exists):
                info["broken"] = True
                info["problems"].append("broken link: points to a folder that no longer exists")
                found.append(info)
                continue
            info["real"] = entry.resolve()
            skill_md = entry / "SKILL.md"
            if not is_file(skill_md):
                info["problems"].append("no SKILL.md inside, so no agent will load it")
            else:
                meta = read_frontmatter(skill_md)
                info["hash"] = sha(skill_md)
                info["name"] = meta.get("name", "")
                if not meta.get("name") or not meta.get("description"):
                    info["problems"].append("SKILL.md is missing its name or description header")
                elif meta["name"] != entry.name:
                    info["problems"].append(f"folder is '{entry.name}' but SKILL.md says name '{meta['name']}'")
            found.append(info)
    return found


def plugin_skill_names(claude_dir: Path) -> set:
    """Names of skills Claude Code gets from installed plugins (shown as plugin:skill)."""
    names = set()
    base = claude_dir / "plugins"
    if not is_dir(base):
        return names
    for root, dirs, files in os.walk(base, followlinks=False):
        dirs[:] = [d for d in dirs if d not in {".trash", "node_modules", ".git"}]
        if "SKILL.md" in files and Path(root).parent.name == "skills":
            names.add(Path(root).name)
    return names


def scan_secrets(paths: list, home: Path) -> list:
    hits = []
    seen = set()
    for top in paths:
        if not exists(top):
            continue
        files = [top] if is_file(top) else []
        if is_dir(top):
            for root, dirs, fnames in os.walk(top, followlinks=False):
                dirs[:] = [d for d in dirs if d not in SKIP_SCAN_DIRS and d not in THIRD_PARTY_DIRS and "venv" not in d]
                for f in fnames:
                    files.append(Path(root) / f)
        for f in files:
            if f.name in LOGIN_FILES or f.suffix.lower() not in TEXT_SUFFIXES or is_link(f) or f in blocked_paths():
                continue
            try:
                if f.stat().st_size > 2_000_000:
                    continue
                lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
            except OSError:
                continue
            for n, line in enumerate(lines, 1):
                for kind, pat in SECRET_PATTERNS:
                    if kind == GENERIC_KIND and f.suffix.lower() not in CONFIG_SUFFIXES:
                        continue
                    if pat.search(line):
                        key = (str(f), n)
                        if key not in seen:
                            seen.add(key)
                            hits.append((tilde(f, home), n, kind))
                        break
    return hits


def dev_lines(path: Path) -> list:
    out = []
    try:
        for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if DEV_PHRASES.search(line):
                out.append((n, line.strip()[:90]))
    except OSError:
        pass
    return out


def check_settings(settings_path: Path) -> list:
    """Plain-language findings about ~/.claude/settings.json."""
    out = []
    if not exists(settings_path):
        if str(settings_path) in BLOCKED:
            return [("info", "Couldn't read the settings file: access was blocked (see 'Couldn't read').")]
        return [("info", "No personal settings file yet. Claude Code uses its defaults.")]
    try:
        data = json.loads(settings_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [("high", f"Settings file can't be read ({exc.__class__.__name__}). Claude Code shows a Settings Error and ignores it. Usual cause: a comment or trailing comma.")]
    perms = data.get("permissions", {}) if isinstance(data.get("permissions"), dict) else {}
    mode = perms.get("defaultMode") or data.get("defaultMode")
    if mode == "bypassPermissions":
        out.append(("high", "Default mode is 'bypassPermissions': agents never ask before deleting or changing files. Docs advise this only inside throwaway containers."))
    if data.get("skipDangerousModePermissionPrompt"):
        out.append(("medium", "The warning before 'dangerous' mode is switched off."))
    broad = [r for r in perms.get("allow", []) if isinstance(r, str) and r in ("Bash", "Bash(*)", "Bash(* *)", "Write", "Edit", "Write(*)", "Edit(*)")]
    if broad:
        out.append(("high", f"Allow rules let agents run any command or edit any file without asking: {', '.join(broad)}"))
    deny = perms.get("deny", [])
    if not any(isinstance(r, str) and ".env" in r for r in deny):
        out.append(("medium", "No rule stops Claude reading secret files such as .env. The workspace settings this kit creates add one."))
    cleanup = data.get("cleanupPeriodDays")
    if cleanup is None:
        out.append(("info", "Conversation history is kept for 30 days (the default). They're stored as plain text, so set cleanupPeriodDays lower if that matters to you."))
    elif not isinstance(cleanup, (int, float)):
        out.append(("high", "cleanupPeriodDays must be a number without quotes. As written it causes a settings error."))
    elif cleanup > 365:
        out.append(("medium", f"Conversation history is kept for {cleanup} days, so in practice it's never cleaned up. "
                              "It's plain text and includes everything agents read, such as pasted keys. Consider 30-90 days."))
    else:
        out.append(("info", f"Conversation history is kept for {cleanup} days."))
    hooks = data.get("hooks", {})
    if isinstance(hooks, dict) and hooks:
        cmds = []
        for event, groups in hooks.items():
            for g in groups if isinstance(groups, list) else []:
                for h in g.get("hooks", []) if isinstance(g, dict) else []:
                    c = str(h.get("command", h.get("type", "")))
                    cmds.append(f"{event}: `{md_escape(c.split()[0] if c.split() else c)[:60]}`")
        out.append(("medium", f"{len(cmds)} hook(s) run automatically. Check each still does what you expect; ones written for software projects "
                              "(tests, linters, git checks) can get in the way in a notes folder: " + "; ".join(cmds[:8])))
    env = data.get("env", {})
    if isinstance(env, dict) and env:
        out.append(("info", f"Sets {len(env)} environment variable(s): {', '.join(sorted(env)[:10])}"))
    return out


def cmd_check(args) -> int:
    home = Path(args.home).expanduser().resolve()
    claude, agents, codex = home / ".claude", home / ".agents", home / ".codex"
    lines = []
    todo = []  # (priority, text)
    w = lines.append

    w(f"# Agent folder check: {TODAY}")
    w("")
    w("Read-only report made by `agent_workspace.py check`. Nothing was changed. "
      "This report contains file paths and settings names, so keep it private. "
      "It never shows secret values, only where they are.")
    w("")

    # Folders overview
    w("## 1. Agent folders on this computer")
    w("")
    w("| Folder | Size | Used by |")
    w("|---|---|---|")
    for p, who in ((claude, "Claude Code (and the Claude desktop app)"), (agents, "Shared skills for Codex and other agents"),
                   (codex, "Codex"), (home / ".claude.json", "Claude Code account and project list (a file)")):
        if exists(p):
            w(f"| `{tilde(p, home)}` | {human_size(folder_size(p))} | {who} |")
        elif str(p) in BLOCKED:
            w(f"| `{tilde(p, home)}` | couldn't read | {who} |")
        else:
            w(f"| `{tilde(p, home)}` | none | {who} |")
    leftovers = [(home / rel) for rel in OTHER_AGENT_FOLDERS if exists(home / rel)]
    for p in leftovers:
        w(f"| `{tilde(p, home)}` | {human_size(folder_size(p))} | Another agent tool. If you no longer use it, it's probably leftover. |")
    if leftovers:
        todo.append((3, f"Review {len(leftovers)} other agent folder(s) in section 1. Remove only those for tools you've uninstalled. Do it in Finder, so they go to the Trash and can be restored."))
    w("")

    # ~/.claude contents
    if is_dir(claude):
        w("## 2. What's inside ~/.claude")
        w("")
        w("| Item | Kind | What it is | Size |")
        w("|---|---|---|---|")
        rows = classify_dir(claude, CLAUDE_ITEMS)
        for name, cat, meaning, size in rows:
            w(f"| `{name}` | {cat} | {md_escape(meaning)} | {human_size(size)} |")
        w("")
        unknown = [r[0] for r in rows if r[1] == OTHER]
        if unknown:
            todo.append((3, f"{len(unknown)} item(s) in ~/.claude aren't in Claude Code's official file list ({', '.join(unknown[:6])}{'...' if len(unknown) > 6 else ''}). Some are Claude Code's own unlisted data. Leave them unless you know a plugin or tool you've removed made them."))
        heaps = [r[0] for r in rows if r[0].endswith(".heapsnapshot")]
        if heaps:
            todo.append((1, f"Delete {len(heaps)} memory dump(s) in ~/.claude ({', '.join(heaps)}). They can contain whole conversations and logins."))
        hist = sum(r[3] for r in rows if r[1] == AUTO)
        w(f"Conversation history and other automatic data use **{human_size(hist)}**. This is stored as plain text. "
          "To remove one project's history, run `claude purge <folder>`. It shows what it will delete and asks first.")
        w("")

    # Codex
    if is_dir(codex):
        w("## 3. What's inside ~/.codex")
        w("")
        w("| Item | Kind | What it is | Size |")
        w("|---|---|---|---|")
        for name, cat, meaning, size in classify_dir(codex, CODEX_ITEMS):
            if cat == OTHER:
                cat, meaning = "Codex data", "Codex's own working data (Codex doesn't document these). Leave it."
            w(f"| `{name}` | {cat} | {md_escape(meaning)} | {human_size(size)} |")
        w("")

    big = []
    for top in (claude, codex, agents):
        for child in listdir(top) if is_dir(top) else []:
            if not is_link(child):
                size = folder_size(child)
                if size >= 100 * 1024 * 1024:
                    big.append((size, tilde(child, home)))
    for p in leftovers:
        size = folder_size(p)
        if size >= 100 * 1024 * 1024:
            big.append((size, tilde(p, home)))
    if big:
        big.sort(reverse=True)
        w("### Biggest items")
        w("")
        for size, name in big[:10]:
            w(f"- `{name}`: {human_size(size)}")
        w("")
        if big[0][0] >= 1024 ** 3:
            todo.append((3, f"Agent folders hold large items, the biggest is {big[0][1]} at {human_size(big[0][0])} (see 'Biggest items'). "
                            "Ask the tool's own settings or docs how to clear old history before removing anything by hand."))

    # Settings
    w("## 4. Claude Code settings")
    w("")
    for level, text in check_settings(claude / "settings.json"):
        tag = {"high": "**Fix**", "medium": "**Review**", "info": "Info"}[level]
        w(f"- {tag}: {text}")
        if level == "high":
            todo.append((1, "Settings: " + text))
        elif level == "medium":
            todo.append((3, "Settings: " + text))
    w("")

    # Instructions
    w("## 5. Personal instruction files")
    w("")
    w("These load in **every** folder you open, so anything written for software projects follows you into your notes.")
    w("")
    inst = [(claude / "CLAUDE.md", "Claude Code"), (codex / "AGENTS.md", "Codex"),
            (codex / "AGENTS.override.md", "Codex (override)"), (home / ".config" / "opencode" / "AGENTS.md", "OpenCode")]
    present = []
    for path, who in inst:
        if exists(path):
            present.append(path)
            size = folder_size(path.resolve())
            link = f" (link to `{tilde(path.resolve(), home)}`)" if is_link(path) else ""
            w(f"- `{tilde(path, home)}`{link}: read by {who}, about {size // 4} tokens.")
            dl = dev_lines(path)
            if dl:
                w(f"  - {len(dl)} line(s) assume a software project:")
                for n, text in dl[:6]:
                    w(f"    - line {n}: `{md_escape(text)}`")
                todo.append((2, f"{tilde(path, home)} has {len(dl)} software-project line(s). Move them into a coding project's own AGENTS.md, or reword them for knowledge work."))
    if not present:
        w("- None found.")
    if is_link(claude / "CLAUDE.md"):
        w("- **Review**: `~/.claude/CLAUDE.md` is a link. The Claude desktop app's Cowork mode skips a linked "
          "`~/.claude/CLAUDE.md`, so Cowork sessions don't get these rules. If you use Cowork, make `~/.claude/CLAUDE.md` "
          "the real file and point the other links at it ([docs](https://code.claude.com/docs/en/memory)).")
        todo.append((3, "Your Claude rules file is a link, which Cowork mode skips (section 5). Only matters if you use Cowork."))
    hashes = {sha(p.resolve()) for p in present if p.name in ("CLAUDE.md", "AGENTS.md")}
    if len(present) >= 2 and len(hashes) > 1:
        w("- Claude Code and Codex get **different** personal instructions. That's fine if it's on purpose. To share one, see the guide's 'One set of instructions' section.")
    w("")

    # Skills
    w("## 6. Personal skills")
    w("")
    skills = find_skills(home)
    synced = claude / "skills" / "synced"
    if is_dir(synced):
        w(f"Skills synced from claude.ai live in `~/.claude/skills/synced` ({len([d for d in listdir(synced) if is_dir(d)])} folder(s)). Claude Code manages them, so leave them alone.")
        w("")
    by_name = {}
    for s in skills:
        by_name.setdefault(s["folder"], []).append(s)
    from_plugins = plugin_skill_names(claude)
    if not skills:
        w("No personal skills found.")
    else:
        w("| Skill | Claude Code sees it | Codex sees it | Notes |")
        w("|---|---|---|---|")
        for name in sorted(by_name, key=str.lower):
            entries = by_name[name]
            def loads(e):
                return not e["broken"] and "hash" in e
            claude_ok = any(e["where"] == "Claude Code" and loads(e) for e in entries)
            codex_ok = any(e["where"] == "Shared (~/.agents)" and loads(e) for e in entries)
            notes = []
            for e in entries:
                for p in e["problems"]:
                    notes.append(f"{e['where']}: {p}")
            reals = {str(e.get("real")) for e in entries if not e["broken"]}
            copies = [e for e in entries if not e["broken"] and not e["is_link"]]
            if len(reals) > 1:
                hashes = {e.get("hash") for e in entries if not e["broken"]}
                if len(hashes) == 1:
                    notes.append("same skill stored twice: keep one copy and link the other")
                else:
                    notes.append("two **different** versions with the same name: pick one")
            if any(e["where"] == "Codex (old place)" for e in copies):
                notes.append("in Codex's old folder: move it to ~/.agents/skills")
            if not claude_ok and name in from_plugins:
                notes.append("Claude Code already has a plugin version")
            w(f"| `{name}` | {'yes' if claude_ok else 'no'} | {'yes' if codex_ok else 'no'} | {md_escape('; '.join(notes)) or 'ok'} |")
        w("")
        broken = [s for s in skills if s["broken"]]
        if broken:
            todo.append((2, f"{len(broken)} skill link(s) are broken: {', '.join(s['folder'] for s in broken[:6])}. Remove the dead links (it removes only the link, not a skill)."))
        dupes = [n for n, es in by_name.items() if len({str(e.get('real')) for e in es if not e['broken']}) > 1]
        if dupes:
            todo.append((2, f"{len(dupes)} skill(s) exist as separate copies: {', '.join(dupes[:6])}. Keep one copy, link the others (link-skills does this for exact copies)."))
        one_sided = [n for n, es in by_name.items() if n not in from_plugins and
                     (not any(e["where"] == "Shared (~/.agents)" for e in es) or not any(e["where"] == "Claude Code" for e in es))]
        if one_sided:
            todo.append((3, f"{len(one_sided)} skill(s) are visible to only one agent. Run `python3 agent_workspace.py link-skills` to see the plan for sharing them."))
        bad = [s for s in skills if s["problems"] and not s["broken"]]
        if bad:
            todo.append((3, f"{len(bad)} skill(s) have a SKILL.md problem (see section 6). Agents may skip them."))
    w("")

    # Secrets
    w("## 7. Possible secrets in settings and skill files")
    w("")
    hits = scan_secrets([claude, agents, codex, home / ".claude.json", home / ".mcp.json"], home)
    if hits:
        w("Plugin folders, Python libraries and examples aren't searched: they hold sample keys, not yours. "
          "Values are hidden. Open each file and look at the line shown. If it's a real key, "
          "rotate it with the service that issued it, then move it out of the file (for example into the connector's sign-in or the macOS Keychain).")
        w("")
        w("| File | Line | Looks like |")
        w("|---|---|---|")
        for f, n, kind in hits[:60]:
            w(f"| `{f}` | {n} | {kind} |")
        if len(hits) > 60:
            w(f"| ... | | {len(hits) - 60} more |")
        todo.append((1, f"{len(hits)} possible secret(s) in config files (section 7). Check each one. Never paste these files into a chat or upload them."))
    else:
        w("None found by the pattern check. This doesn't prove a file is secret-free.")
    w("")

    # Junk
    w("## 8. Clutter")
    w("")
    ds, copies = 0, []
    for top in (claude, agents, codex):
        if not is_dir(top):
            continue
        for root, dirs, files in os.walk(top, followlinks=False):
            dirs[:] = [d for d in dirs if d not in SKIP_SCAN_DIRS]
            for f in files:
                if f == ".DS_Store":
                    ds += 1
                elif BACKUP_NAME.search(f):
                    copies.append(tilde(Path(root) / f, home))
    w(f"- `.DS_Store` files (Finder clutter, harmless): {ds}")
    if copies:
        w(f"- Leftover copies or backups ({len(copies)}):")
        for c in copies[:20]:
            w(f"  - `{c}`")
        todo.append((3, f"{len(copies)} leftover copy/backup file(s) in agent folders (section 8). Check them, then move any you don't need to the Trash."))
    else:
        w("- No leftover copies found.")
    w("")

    if BLOCKED:
        w("## 9. Couldn't read")
        w("")
        w("macOS or the app running this check blocked these paths, so the report says nothing about them. "
          "That's a privacy protection, not a problem with the files. To include them, run the check from the Terminal app.")
        w("")
        for b in BLOCKED[:30]:
            w(f"- `{tilde(Path(b), home)}`")
        w("")

    # Summary at top
    todo.sort(key=lambda t: t[0])
    head = ["## What to do next", ""]
    if todo:
        label = {1: "Do first", 2: "Soon", 3: "When convenient"}
        for i, (prio, text) in enumerate(todo, 1):
            head.append(f"{i}. **{label[prio]}:** {text}")
    else:
        head.append("Nothing urgent found.")
    head += ["", "Official references: [the .claude folder](https://code.claude.com/docs/en/claude-directory), "
             "[CLAUDE.md and AGENTS.md](https://code.claude.com/docs/en/memory), "
             "[Claude Code skills](https://code.claude.com/docs/en/skills), "
             "[Codex skills](https://developers.openai.com/codex/skills).", ""]
    report = "\n".join(lines[:4] + head + lines[4:]) + "\n"

    out = Path(args.report).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"Report written to {out.resolve()}")
    print(f"{len(todo)} item(s) in 'What to do next'.")
    return 0


# ---------------------------------------------------------------------------
# link-skills
# ---------------------------------------------------------------------------
def cmd_link_skills(args) -> int:
    home = Path(args.home).expanduser().resolve()
    shared = home / ".agents" / "skills"
    claude_skills = home / ".claude" / "skills"
    backup_root = home / "agent-kit-backups" / STAMP
    plan = Plan("Share personal skills between Claude Code and Codex")

    if not shared.exists():
        plan.add(f"Create the shared skills folder {tilde(shared, home)}",
                 lambda: shared.mkdir(parents=True, exist_ok=True),
                 f"delete the empty folder {tilde(shared, home)}")
    if not claude_skills.exists():
        plan.add(f"Create {tilde(claude_skills, home)}", lambda: claude_skills.mkdir(parents=True, exist_ok=True),
                 f"delete the empty folder {tilde(claude_skills, home)}")

    shared_names = {}
    if shared.is_dir():
        for e in sorted(shared.iterdir()):
            if not e.name.startswith(".") and e.exists() and (e / "SKILL.md").is_file():
                shared_names[e.name] = e

    # 1. Shared skills Claude Code can't see yet -> add a link.
    from_plugins = plugin_skill_names(home / ".claude")
    skipped = []
    for name, src in shared_names.items():
        dst = claude_skills / name
        if name in from_plugins and not dst.exists() and not dst.is_symlink():
            skipped.append(name)
            continue
        if dst.is_symlink() and not dst.exists():
            plan.note(f"'{name}': ~/.claude/skills has a broken link with this name. Remove that link, then run again.")
        elif not dst.exists():
            def mk(src=src, dst=dst):
                os.symlink(str(src), str(dst))
            plan.add(f"Let Claude Code see '{name}' (link in ~/.claude/skills -> ~/.agents/skills/{name})", mk,
                     f"delete the link {tilde(dst, home)} (the skill itself stays in ~/.agents/skills)")
        elif dst.resolve() != src.resolve():
            if sha(dst / "SKILL.md") == sha(src / "SKILL.md"):
                plan.note(f"'{name}' is stored twice with the same SKILL.md. Delete the copy in ~/.claude/skills yourself, or move it to the Trash, then run again to link it.")
            else:
                plan.note(f"'{name}' has two different versions (~/.claude/skills and ~/.agents/skills). Decide which to keep; this tool won't choose.")

    if skipped:
        plan.note(f"{len(skipped)} shared skill(s) not linked because Claude Code already gets them from a plugin "
                  f"(a link would make a duplicate): {', '.join(skipped[:8])}{'...' if len(skipped) > 8 else ''}")

    # 2. Claude-only skills -> move into the shared folder (only with --adopt).
    if claude_skills.is_dir():
        for e in sorted(claude_skills.iterdir()):
            if e.name.startswith(".") or e.name == "synced" or e.is_symlink() or not e.is_dir():
                continue
            if not (e / "SKILL.md").is_file() or e.name in shared_names:
                continue
            if not args.adopt:
                plan.note(f"'{e.name}' is only in ~/.claude/skills, so Codex can't see it. Add --adopt to move it to ~/.agents/skills and leave a link behind.")
                continue

            def adopt(src=e, name=e.name):
                target = shared / name
                backup = backup_root / "claude-skills" / name
                shutil.copytree(str(src), str(target), symlinks=True)
                if sha(target / "SKILL.md") != sha(src / "SKILL.md"):
                    shutil.rmtree(str(target))
                    raise RuntimeError("copy check failed; original left untouched")
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(backup))
                try:
                    os.symlink(str(target), str(src))
                except OSError:
                    shutil.move(str(backup), str(src))
                    raise
            plan.add(f"Move '{e.name}' to ~/.agents/skills, keep a backup, and leave a link so Claude Code still sees it",
                     adopt,
                     f"delete the link {tilde(e, home)}, move {tilde(backup_root / 'claude-skills' / e.name, home)} back to "
                     f"{tilde(claude_skills, home)}, and delete {tilde(shared / e.name, home)}")

    # 3. Codex's old skills folder.
    old = home / ".codex" / "skills"
    if old.is_dir():
        olds = [d.name for d in old.iterdir() if d.is_dir() and not d.name.startswith(".")]
        if olds:
            plan.note(f"{len(olds)} skill(s) in ~/.codex/skills ({', '.join(olds[:5])}). Current Codex docs list ~/.agents/skills. Move them there by hand after checking your Codex version.")

    plan.show()
    if not args.apply:
        print("\nThis was a preview. Nothing changed. Add --apply to do the numbered steps.")
        return 0
    ok = plan.apply(home / "agent-kit-backups" / "agent-kit-log.md")
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# setup FOLDER
# ---------------------------------------------------------------------------
def git_available() -> bool:
    if not shutil.which("git"):
        return False
    if sys.platform == "darwin" and shutil.which("git") == "/usr/bin/git":
        # /usr/bin/git is a stub until the Command Line Tools are installed;
        # calling it would pop up an installer. Check quietly first.
        r = subprocess.run(["xcode-select", "-p"], capture_output=True)
        return r.returncode == 0
    return True


def inside_git_repo(folder: Path) -> Path | None:
    for p in [folder, *folder.parents]:
        if (p / ".git").exists():
            return p
    return None


def cmd_setup(args) -> int:
    home = Path(args.home).expanduser().resolve()
    ws = Path(args.folder).expanduser().resolve()
    if not ws.is_dir():
        print(f"Not a folder: {ws}")
        return 2
    forbidden = [home, Path("/"), home / ".claude", home / ".agents", home / ".codex", home / "Library"]
    # Cloud-synced folders (iCloud Obsidian vaults, Dropbox, Google Drive) live under ~/Library but are fine.
    cloud = [home / "Library" / "Mobile Documents", home / "Library" / "CloudStorage"]
    in_cloud = any(str(ws).startswith(str(c) + os.sep) for c in cloud)
    if ws in forbidden or ws in cloud or (not in_cloud and any(str(ws).startswith(str(f) + os.sep) for f in forbidden[2:])):
        print(f"Refusing to set up {ws}: pick a specific notes or project folder, not your home folder or an app's settings folder.")
        return 2

    plan = Plan(f"Set up {ws.name} for coding agents")
    created = []

    def write_template(name: str, dest: Path, description: str):
        if dest.exists() or dest.is_symlink():
            return False

        def do(src=TEMPLATES / name, dest=dest):
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("x", encoding="utf-8") as fh:  # "x" = never overwrite
                fh.write(src.read_text(encoding="utf-8"))
        plan.add(description, do, f"delete {dest}")
        created.append(dest)
        return True

    agents_md, claude_md = ws / "AGENTS.md", ws / "CLAUDE.md"
    if claude_md.exists() and not agents_md.exists():
        plan.note("CLAUDE.md already exists. The kit adds AGENTS.md next to it but doesn't touch your CLAUDE.md. "
                  "To share it with other agents, move its contents into AGENTS.md, then make CLAUDE.md just the line '@AGENTS.md'.")
    write_template("AGENTS.md", agents_md, "Add AGENTS.md: the one instruction file every coding agent reads (edit it to describe this folder)")
    if not claude_md.exists():
        write_template("CLAUDE.md", claude_md, "Add CLAUDE.md containing '@AGENTS.md', so every Claude Code version reads the same instructions")
    elif "@AGENTS.md" not in claude_md.read_text(encoding="utf-8", errors="replace"):
        plan.note("Your CLAUDE.md doesn't import AGENTS.md. Recent Claude Code then reads only CLAUDE.md here. Add a first line '@AGENTS.md' when you're ready.")

    skills_dir = ws / ".agents" / "skills"
    write_template("skills-README.md", skills_dir / "README.md",
                   "Add .agents/skills/: workspace-only skills, shared by Codex and (through links) Claude Code")
    write_template("claude-settings.json", ws / ".claude" / "settings.json",
                   "Add .claude/settings.json: stops Claude reading secret files and makes it ask before deleting, moving or uploading")
    if not (ws / ".gitignore").exists():
        write_template("gitignore", ws / ".gitignore", "Add .gitignore: keeps secrets, app clutter and big videos out of the undo history")
    else:
        current = (ws / ".gitignore").read_text(encoding="utf-8", errors="replace")
        missing = [l for l in (TEMPLATES / "gitignore").read_text(encoding="utf-8").splitlines()
                   if l and not l.startswith("#") and l not in current]
        if missing:
            plan.note(f".gitignore exists; consider adding: {', '.join(missing[:8])}")

    # Link workspace skills for Claude Code (relative links, so the folder can move).
    if skills_dir.is_dir():
        for e in sorted(skills_dir.iterdir()):
            if e.is_dir() and (e / "SKILL.md").is_file():
                link = ws / ".claude" / "skills" / e.name
                if not link.exists() and not link.is_symlink():
                    def mk(link=link, name=e.name):
                        link.parent.mkdir(parents=True, exist_ok=True)
                        os.symlink(os.path.join("..", "..", ".agents", "skills", name), str(link))
                    plan.add(f"Let Claude Code see workspace skill '{e.name}' (link in .claude/skills)", mk, f"delete the link {link}")

    # Local undo history.
    synced_folder = any(h in str(ws) for h in SYNC_HINTS)
    repo = inside_git_repo(ws)
    if repo:
        plan.note(f"Undo history already exists ({repo}). Agents that need a git repository will work here.")
    elif synced_folder and not args.git_in_synced_folder:
        plan.note("This folder syncs through iCloud/Dropbox/Google Drive/OneDrive. Sync services can corrupt git's undo history, so the kit skips it. "
                  "Without it, Codex may ask you to confirm the folder, and its scripted mode (codex exec) needs --skip-git-repo-check. "
                  "To create the history anyway, add --git-in-synced-folder.")
    elif not git_available():
        plan.note("git isn't installed, so the undo history is skipped. Installing Apple's Command Line Tools adds it: run 'xcode-select --install'.")
    else:
        def git_init(ws=ws):
            subprocess.run(["git", "init", "-q"], cwd=ws, check=True)
        plan.add("Start a local undo history (git). It stays on this computer and is never uploaded unless you set that up.",
                 git_init, f"delete the hidden folder {ws / '.git'} (your files are not affected)")
        size = folder_size(ws)
        if size <= args.snapshot_limit_mb * 1024 * 1024:
            def snapshot(ws=ws):
                ident = []
                for key, fallback in (("user.name", "Me"), ("user.email", "me@localhost")):
                    r = subprocess.run(["git", "config", key], cwd=ws, capture_output=True, text=True)
                    if not r.stdout.strip():
                        ident += ["-c", f"{key}={fallback}"]
                subprocess.run(["git", "add", "-A"], cwd=ws, check=True)
                subprocess.run(["git", *ident, "commit", "-q", "-m", "Starting point before using agents"], cwd=ws, check=True)
            plan.add(f"Save a first checkpoint of everything ({human_size(size)}), so any agent change can be undone",
                     snapshot, "nothing to undo: a checkpoint doesn't change your files")
        else:
            plan.note(f"Folder is {human_size(size)}, over {args.snapshot_limit_mb} MB, so no first checkpoint was planned. "
                      "Check .gitignore covers big media first, then ask an agent to 'save a checkpoint'.")

    plan.show()
    if not args.apply:
        print("\nThis was a preview. Nothing changed. Add --apply to do the numbered steps.")
        return 0
    ok = plan.apply(ws / ".agents" / "kit-log.md")
    if ok:
        print("\nNext: open AGENTS.md and fill in the parts marked FILL IN.")
    return 0 if ok else 1


# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Check, tidy and set up folders for coding agents. Preview by default.")
    parser.add_argument("--home", default=str(Path.home()), help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)

    c = sub.add_parser("check", help="Read-only report on your agent folders")
    c.add_argument("--report", default=f"agent-folder-check-{TODAY}.md", help="where to save the report")
    c.set_defaults(func=cmd_check)

    l = sub.add_parser("link-skills", help="Share personal skills between Claude Code and Codex")
    l.add_argument("--adopt", action="store_true", help="also move Claude-only skills into ~/.agents/skills (keeps a backup)")
    l.add_argument("--apply", action="store_true", help="make the changes (otherwise preview only)")
    l.set_defaults(func=cmd_link_skills)

    s = sub.add_parser("setup", help="Prepare a notes/knowledge folder for coding agents")
    s.add_argument("folder", help="the workspace folder, e.g. ~/Documents/Notes")
    s.add_argument("--apply", action="store_true", help="make the changes (otherwise preview only)")
    s.add_argument("--git-in-synced-folder", action="store_true", help="create undo history even in an iCloud/Dropbox folder")
    s.add_argument("--snapshot-limit-mb", type=int, default=500, help=argparse.SUPPRESS)
    s.set_defaults(func=cmd_setup)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except PermissionError as exc:
        print(f"macOS blocked access to {exc.filename}. Nothing else was changed. "
              "Run the command from the Terminal app, or allow access when asked.")
        return 3


if __name__ == "__main__":
    sys.exit(main())
