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

# agent id: (user-level skills folder, project-level skills folder, name). Ids follow the open skills CLI.
AGENTS = {
    'aider-desk': ('~/.aider-desk/skills', '.aider-desk/skills', 'AiderDesk'),
    'adal': ('~/.adal/skills', '.adal/skills', 'AdaL'),
    'amp': ('~/.config/agents/skills', '.agents/skills', 'Amp'),
    'antigravity': ('~/.gemini/config/skills', '.agents/skills', 'Antigravity'),
    'antigravity-cli': ('~/.gemini/config/skills', '.agents/skills', 'Antigravity CLI'),
    'astrbot': ('~/.astrbot/data/skills', 'data/skills', 'AstrBot'),
    'augment': ('~/.augment/skills', '.augment/skills', 'Augment'),
    'autohand-code': ('~/.autohand/skills', '.autohand/skills', 'Autohand Code CLI'),
    'claude-code': ('~/.claude/skills', '.claude/skills', 'Claude Code'),
    'cline': ('~/.agents/skills', '.agents/skills', 'Cline'),
    'codearts-agent': ('~/.codeartsdoer/skills', '.codeartsdoer/skills', 'CodeArts Agent'),
    'codebuddy': ('~/.codebuddy/skills', '.codebuddy/skills', 'CodeBuddy'),
    'codemaker': ('~/.codemaker/skills', '.codemaker/skills', 'Codemaker'),
    'codestudio': ('~/.codestudio/skills', '.codestudio/skills', 'Code Studio'),
    'codex': ('~/.agents/skills', '.agents/skills', 'Codex'),
    'command-code': ('~/.commandcode/skills', '.commandcode/skills', 'Command Code'),
    'continue': ('~/.continue/skills', '.continue/skills', 'Continue'),
    'cortex': ('~/.snowflake/cortex/skills', '.cortex/skills', 'Cortex Code'),
    'crush': ('~/.config/crush/skills', '.crush/skills', 'Crush'),
    'cursor': ('~/.cursor/skills', '.agents/skills', 'Cursor'),
    'deepagents': ('~/.deepagents/agent/skills', '.agents/skills', 'Deep Agents'),
    'devin': ('~/.config/devin/skills', '.devin/skills', 'Devin for Terminal'),
    'dexto': ('~/.agents/skills', '.agents/skills', 'Dexto'),
    'droid': ('~/.factory/skills', '.agents/skills', 'Droid (Factory)'),
    'eve': (None, 'agent/skills', 'Eve'),
    'firebender': ('~/.firebender/skills', '.agents/skills', 'Firebender'),
    'forgecode': ('~/.forge/skills', '.forge/skills', 'ForgeCode'),
    'fx': ('~/.agents/skills', '.agents/skills', 'fx'),
    'gemini-cli': ('~/.gemini/skills', '.agents/skills', 'Gemini CLI'),
    'github-copilot': ('~/.copilot/skills', '.agents/skills', 'GitHub Copilot'),
    'goose': ('~/.config/goose/skills', '.goose/skills', 'Goose'),
    'grok': ('~/.grok/skills', '.grok/skills', 'Grok Build'),
    'hermes-agent': ('~/.hermes/skills', '.hermes/skills', 'Hermes Agent'),
    'bob': ('~/.bob/skills', '.bob/skills', 'IBM Bob'),
    'iflow-cli': ('~/.iflow/skills', '.iflow/skills', 'iFlow CLI'),
    'inference-sh': ('~/.inferencesh/skills', '.inferencesh/skills', 'inference.sh'),
    'jazz': ('~/.jazz/skills', '.jazz/skills', 'Jazz'),
    'junie': ('~/.junie/skills', '.junie/skills', 'Junie'),
    'kilo': ('~/.kilo/skills', '.agents/skills', 'Kilo Code'),
    'kimchi': ('~/.config/kimchi/harness/skills', '.kimchi/skills', 'Kimchi'),
    'kimi-code-cli': ('~/.agents/skills', '.agents/skills', 'Kimi Code CLI'),
    'kiro-cli': ('~/.kiro/skills', '.kiro/skills', 'Kiro CLI'),
    'kode': ('~/.kode/skills', '.kode/skills', 'Kode'),
    'lingma': ('~/.lingma/skills', '.lingma/skills', 'Lingma'),
    'loaf': ('~/.agents/skills', '.agents/skills', 'Loaf'),
    'mcpjam': ('~/.mcpjam/skills', '.mcpjam/skills', 'MCPJam'),
    'minimax-code': ('~/.minimax/skills', '.minimax/skills', 'MiniMax Code'),
    'mistral-vibe': ('~/.vibe/skills', '.vibe/skills', 'Mistral Vibe'),
    'moxby': ('~/.moxby/skills', '.moxby/skills', 'Moxby'),
    'mux': ('~/.mux/skills', '.mux/skills', 'Mux'),
    'neovate': ('~/.neovate/skills', '.neovate/skills', 'Neovate'),
    'ona': ('~/.ona/skills', '.ona/skills', 'Ona'),
    'openclaw': ('~/.openclaw/skills', 'skills', 'OpenClaw'),
    'opencode': ('~/.config/opencode/skills', '.agents/skills', 'OpenCode'),
    'openhands': ('~/.openhands/skills', '.openhands/skills', 'OpenHands'),
    'pi': ('~/.agents/skills', '.agents/skills', 'Pi'),
    'pochi': ('~/.pochi/skills', '.pochi/skills', 'Pochi'),
    'posit-assistant': ('~/.posit/assistant/skills', '.posit/assistant/skills', 'Posit Assistant'),
    'promptscript': (None, '.agents/skills', 'PromptScript'),
    'qoder': ('~/.qoder/skills', '.qoder/skills', 'Qoder'),
    'qoder-cn': ('~/.qoder-cn/skills', '.qoder/skills', 'Qoder CN'),
    'qwen-code': ('~/.qwen/skills', '.qwen/skills', 'Qwen Code'),
    'reasonix': ('~/.reasonix/skills', '.reasonix/skills', 'Reasonix'),
    'replit': ('~/.config/agents/skills', '.agents/skills', 'Replit'),
    'roo': ('~/.roo/skills', '.roo/skills', 'Roo Code'),
    'rovodev': ('~/.rovodev/skills', '.rovodev/skills', 'Rovo Dev'),
    'sarvam-code': ('~/.agents/skills', '.agents/skills', 'Sarvam Code'),
    'tabnine-cli': ('~/.tabnine/agent/skills', '.tabnine/agent/skills', 'Tabnine CLI'),
    'terramind': ('~/.terramind/skills', '.terramind/skills', 'Terramind'),
    'tinycloud': ('~/.tinycloud/skills', '.tinycloud/skills', 'Tinycloud'),
    'trae': ('~/.trae/skills', '.trae/skills', 'Trae'),
    'trae-cn': ('~/.trae-cn/skills', '.trae/skills', 'Trae CN'),
    'universal': ('~/.config/agents/skills', '.agents/skills', 'Universal (.agents)'),
    'warp': ('~/.agents/skills', '.agents/skills', 'Warp'),
    'windsurf': ('~/.codeium/windsurf/skills', '.windsurf/skills', 'Windsurf'),
    'zcode': ('~/.zcode/skills', '.zcode/skills', 'ZCode'),
    'zed': ('~/.agents/skills', '.agents/skills', 'Zed'),
    'zencoder': ('~/.zencoder/skills', '.zencoder/skills', 'Zencoder'),
    'zenflow': ('~/.zencoder/skills', '.zencoder/skills', 'Zenflow'),
}
ALIASES = {"copilot": "github-copilot", "agents": "cline", "factory": "droid", "hermes": "hermes-agent", "kimi": "kimi-code-cli", "kiro": "kiro-cli", "qwen": "qwen-code", "roo-code": "roo"}
UPLOAD = {"chatgpt": "ChatGPT (upload the zip under Skills)",
          "claude-apps": "Claude on the web and desktop (upload the zip under Settings, Capabilities, Skills)"}


def agents_markdown(lang="en"):
    """The table of supported agents for the READMEs."""
    head = {"en": "| Agent | Id | User folder | Project folder |", "id": "| Agent | Id | Folder pengguna | Folder proyek |"}[lang]
    rows = [head, "|---|---|---|---|"]
    for aid, (user, proj, name) in sorted(AGENTS.items(), key=lambda kv: kv[1][2].lower()):
        u = f"`{user}/fskill`" if user else ("project only" if lang == "en" else "hanya proyek")
        rows.append(f"| {name} | `{aid}` | {u} | `{proj}/fskill` |")
    return "\n".join(rows)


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
    p.add_argument("agent", nargs="?", help="agent id; see --list")
    p.add_argument("--project", help="install for one project folder instead of for your user")
    p.add_argument("--path", help="install into this exact folder (for agents or versions not listed)")
    p.add_argument("--safety", metavar="FOLDER", help="also write the Claude Code safety settings into FOLDER/.claude/")
    p.add_argument("--dry-run", action="store_true", help="show where it would install, change nothing")
    p.add_argument("--force", action="store_true", help="replace a folder this script did not install")
    p.add_argument("--list", action="store_true", help="list the agents and where each installs")
    p.add_argument("--markdown", choices=["en", "id"], help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if a.markdown:
        print(agents_markdown(a.markdown))
        return 0
    if a.list or not a.agent:
        for name, (user, proj, note) in AGENTS.items():
            print(f"{name:<16} {note:<22} user: {user + '/fskill' if user else '(project only)':<40} project: {proj}/fskill")
        for name, note in UPLOAD.items():
            print(f"{name:<16} builds dist/fskill-<version>.zip for upload: {note}")
        return 0
    if a.agent:
        a.agent = ALIASES.get(a.agent, a.agent)
        if a.agent not in AGENTS and a.agent not in UPLOAD:
            p.error(f"unknown agent '{a.agent}'; run with --list to see the ids")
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
