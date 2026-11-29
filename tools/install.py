#!/usr/bin/env python3
"""Install fskill for an AI agent: copy the skill into the folder that agent reads.

    python tools/install.py --list
    python tools/install.py claude-code
    python tools/install.py codex --project C:\\work\\books
    python tools/install.py chatgpt                      (builds the zip to upload)
    python tools/install.py claude-code --safety C:\\work\\books

Run it again after `git pull` to update. It only replaces a folder it installed itself.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ["SKILL.md", "LICENSE", "modules", "references", "checks"]
MARKER = ".fskill-install.json"

# agent: (user-level skills folder, project-level skills folder, notes); None means not available
AGENTS = {
    "claude-code": ("~/.claude/skills", ".claude/skills", "Claude Code"),
    "codex": ("~/.codex/skills", ".agents/skills", "OpenAI Codex CLI and app"),
    "antigravity": ("~/.gemini/config/skills", ".agents/skills", "Google Antigravity"),
    "gemini-cli": ("~/.gemini/skills", ".gemini/skills", "Gemini CLI"),
    "cursor": (None, ".cursor/skills", "Cursor (project only)"),
    "copilot": ("~/.copilot/skills", ".github/skills", "GitHub Copilot CLI and coding agent"),
    "agents": ("~/.agents/skills", ".agents/skills", "Any agent that reads the shared .agents/skills folder"),
}
UPLOAD = {"chatgpt": "ChatGPT (upload the zip under Skills)",
          "claude-apps": "Claude on the web and desktop (upload the zip under Settings, Capabilities, Skills)"}


def version():
    sys.path.insert(0, str(ROOT / "tools"))
    import package_skill
    return package_skill.version()


def target_for(agent, project=None, path=None):
    if path:
        return Path(path).expanduser().resolve()
    user, proj, _ = AGENTS[agent]
    if project:
        return (Path(project).expanduser() / proj / "fskill").resolve()
    if user is None:
        raise SystemExit(f"{agent} reads skills per project only; add --project <your project folder>")
    return (Path(user).expanduser() / "fskill").resolve()


def install(target, dry_run=False, force=False):
    if target.exists():
        mine = (target / MARKER).exists()
        if not mine and not force:
            raise SystemExit(f"{target} exists and was not installed by this script; remove it or use --force")
        if target.resolve() == ROOT:
            raise SystemExit("the target is this repository itself; choose another folder")
    if dry_run:
        return target
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    for part in PARTS:
        src = ROOT / part
        if src.is_dir():
            shutil.copytree(src, target / part, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(src, target / part)
    (target / MARKER).write_text(json.dumps({"version": version(), "source": str(ROOT)}, indent=2), encoding="utf-8")
    return target


def write_safety(folder):
    dest = Path(folder).expanduser().resolve() / ".claude" / "settings.json"
    if dest.exists():
        raise SystemExit(f"{dest} already exists; merge templates/claude-settings.json into it by hand")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "templates" / "claude-settings.json", dest)
    return dest


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("agent", nargs="?", choices=sorted(list(AGENTS) + list(UPLOAD)))
    p.add_argument("--project", help="install for one project folder instead of for your user")
    p.add_argument("--path", help="install into this exact folder (for agents or versions not listed)")
    p.add_argument("--safety", metavar="FOLDER", help="also write the Claude Code safety settings into FOLDER/.claude/")
    p.add_argument("--dry-run", action="store_true", help="show where it would install, change nothing")
    p.add_argument("--force", action="store_true", help="replace a folder this script did not install")
    p.add_argument("--list", action="store_true", help="list the agents and where each installs")
    a = p.parse_args(argv)
    if a.list or not a.agent:
        for name, (user, proj, note) in AGENTS.items():
            print(f"{name:<12} user: {user + '/fskill' if user else '-':<32} project: {proj}/fskill   {note}")
        for name, note in UPLOAD.items():
            print(f"{name:<12} builds dist/fskill-<version>.zip   {note}")
        return 0
    if a.agent in UPLOAD:
        sys.path.insert(0, str(ROOT / "tools"))
        import package_skill
        out = package_skill.build()
        print(f"Built {out}")
        print(f"Next: {UPLOAD[a.agent]}.")
        return 0
    target = install(target_for(a.agent, a.project, a.path), a.dry_run, a.force)
    print(f"{'Would install' if a.dry_run else 'Installed'} fskill {version()} for {AGENTS[a.agent][2]} in {target}")
    if a.safety and not a.dry_run:
        print(f"Safety settings written to {write_safety(a.safety)}")
    if not a.dry_run:
        print("Restart the agent if it was open, so it finds the new skill.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
