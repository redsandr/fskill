#!/usr/bin/env python3
"""Install fskill for an AI agent: copy the skill into the folder that agent reads.

    python tools/install.py --list
    python tools/install.py claude-code
    python tools/install.py codex --project C:\\work\\books
    python tools/install.py chatgpt                      (builds the zip to upload)
    python tools/install.py claude-code --safety C:\\work\\books
    python tools/install.py --check                      (installed versions against the latest release)
    python tools/install.py update                       (git pull, then refresh every install made by this script)

It only replaces a folder it installed itself.
"""
import argparse
import json
import re
import shutil
import stat
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "fskill"
PARTS = ["SKILL.md", "LICENSE", "modules", "references", "checks"]
MARKER = ".fskill-install.json"
REPO = "redsandr/fskill"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"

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


def _remove_readonly(function, path, exc_info):
    if not isinstance(exc_info[1], PermissionError):
        raise exc_info[1]
    Path(path).chmod(stat.S_IREAD | stat.S_IWRITE | stat.S_IEXEC)
    function(path)


def install(target, dry_run=False, force=False):
    target = Path(target).resolve()
    source = SKILL.resolve()
    repo = ROOT.resolve()
    if target == repo or target in repo.parents or target == source or source in target.parents or target in source.parents:
        raise SystemExit("the target overlaps the source repository or skill; choose another folder")
    if target.exists():
        mine = (target / MARKER).exists()
        if not mine and not force:
            raise SystemExit(f"{target} exists and was not installed by this script; remove it or use --force")
        if target.resolve() == ROOT:
            raise SystemExit("the target is this repository itself; choose another folder")
    if dry_run:
        return target
    if target.exists():
        shutil.rmtree(target, onerror=_remove_readonly)
    target.mkdir(parents=True)
    for part in PARTS:
        src = SKILL / part
        if src.is_dir():
            shutil.copytree(src, target / part, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(src, target / part)
    (target / MARKER).write_text(json.dumps({"version": version(), "source": str(ROOT)}, indent=2), encoding="utf-8")
    return target


def installed_version(folder):
    """(version, how) of an fskill folder, or None when the folder holds no fskill."""
    folder = Path(folder)
    if (folder / MARKER).exists():
        try:
            return json.loads((folder / MARKER).read_text(encoding="utf-8")).get("version", "?"), "installer"
        except (OSError, ValueError):
            return "?", "installer"
    skill = folder / "SKILL.md"
    if skill.exists():
        text = skill.read_text(encoding="utf-8", errors="replace")
        if re.search(r"(?m)^name:\s*fskill\s*$", text):
            m = re.search(r'(?m)^\s+version:\s*"?([\d.]+)"?', text)
            return (m.group(1) if m else "?"), "skills CLI or by hand"
    return None


def find_installs(folders=None, project=None):
    """Every fskill install in the agents' user folders (and one project folder), with the agents that read it."""
    if folders is None:
        folders = {}
        for aid, (user, proj, name) in AGENTS.items():
            if user:
                folders.setdefault(Path(user).expanduser() / "fskill", []).append(name)
            if project:
                folders.setdefault(Path(project).expanduser() / proj / "fskill", []).append(name)
    found = []
    for folder, names in folders.items():
        info = installed_version(folder)
        if info:
            found.append((Path(folder), info[0], info[1], names))
    return found


def latest_release(url=LATEST_URL, timeout=10):
    """The version number of the latest GitHub release, or None when it cannot be reached."""
    req = urllib.request.Request(url, headers={"User-Agent": "fskill-installer", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r).get("tag_name", "").lstrip("v") or None
    except (OSError, ValueError):
        return None


def newer(a, b):
    """True when version a is newer than version b."""
    def parts(v):
        return tuple(int(x) for x in re.findall(r"\d+", v or "0"))[:3]
    return parts(a) > parts(b)


def cmd_check(project=None, latest=None, installs=None):
    latest = latest if latest is not None else latest_release()
    installs = installs if installs is not None else find_installs(project=project)
    here = version()
    print(f"Latest release: {latest or 'unknown (no connection to GitHub)'}")
    print(f"This copy of the repository: {here}")
    if not installs:
        print("No fskill install found in the agents' folders.")
    behind = 0
    for folder, ver, how, names in installs:
        old = latest and ver != "?" and newer(latest, ver)
        behind += bool(old)
        state = "update available" if old else ("up to date" if latest and ver != "?" else "")
        print(f"  {ver:<8} {state:<17} {folder}  ({', '.join(names[:3])}{', ...' if len(names) > 3 else ''}; {how})")
    if behind:
        print("Update: python tools/install.py update   (for installs made with npx: npx skills update)")
    if latest and newer(latest, here):
        print("This repository is behind the latest release; update runs git pull first.")
    return 0


def cmd_update(project=None, pull=True, installs=None):
    if pull:
        if (ROOT / ".git").exists():
            r = subprocess.run(["git", "-C", str(ROOT), "pull", "--ff-only"], capture_output=True, text=True)
            print((r.stdout or r.stderr).strip() or "git pull done")
            if r.returncode:
                print("git pull failed; fix it, then run update again. Nothing was reinstalled.")
                return 1
        else:
            print("This copy is not a git clone; download the latest release, then run update from it.")
    installs = installs if installs is not None else find_installs(project=project)
    mine = [i for i in installs if i[2] == "installer"]
    if not mine:
        print("No install made by this script was found. Install with: python tools/install.py <agent>")
    for folder, ver, _, _ in mine:
        install(folder)
        print(f"Updated {folder}: {ver} -> {version()}")
    for folder, _, _, _ in [i for i in installs if i[2] != "installer"]:
        print(f"Not touched {folder}: installed another way; for npx installs run: npx skills update")
    if mine:
        print("Restart the agents that were open, so they load the new version.")
    return 0


def write_safety(folder):
    dest = Path(folder).expanduser().resolve() / ".claude" / "settings.json"
    if dest.exists():
        raise SystemExit(f"{dest} already exists; merge templates/claude-settings.json into it by hand")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "templates" / "claude-settings.json", dest)
    return dest


def update_hook_command(target):
    """The command the Claude Code session-start hook runs: a silent check, one line when a newer release exists."""
    return f'python "{Path(target) / "checks" / "fcheck.py"}" update-check --quiet'


def add_update_hook(settings_file, command, dry_run=False):
    """Add a SessionStart hook to a Claude Code settings file. Other settings are kept; a backup is made first.

    Returns "added", "present" (already there) or "dry-run".
    """
    settings_file = Path(settings_file)
    data = {}
    if settings_file.exists():
        try:
            data = json.loads(settings_file.read_text(encoding="utf-8"))
        except ValueError:
            raise SystemExit(f"{settings_file} is not valid JSON; fix it, then run again. Nothing was changed.")
    entries = data.setdefault("hooks", {}).setdefault("SessionStart", [])
    for entry in entries:
        for hook in entry.get("hooks", []):
            if "update-check" in hook.get("command", ""):
                return "present"
    entries.append({"hooks": [{"type": "command", "command": command}]})
    if dry_run:
        return "dry-run"
    settings_file.parent.mkdir(parents=True, exist_ok=True)
    if settings_file.exists():
        shutil.copy2(settings_file, settings_file.with_suffix(".json.fskill-bak"))
    settings_file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return "added"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("agent", nargs="?", help="agent id; see --list")
    p.add_argument("--project", help="install for one project folder instead of for your user")
    p.add_argument("--path", help="install into this exact folder (for agents or versions not listed)")
    p.add_argument("--safety", metavar="FOLDER", help="also write the Claude Code safety settings into FOLDER/.claude/")
    p.add_argument("--dry-run", action="store_true", help="show where it would install, change nothing")
    p.add_argument("--force", action="store_true", help="replace a folder this script did not install")
    p.add_argument("--list", action="store_true", help="list the agents and where each installs")
    p.add_argument("--check", action="store_true", help="show installed versions and the latest release")
    p.add_argument("--no-pull", action="store_true", help="with update: reinstall from this copy without git pull")
    p.add_argument("--markdown", choices=["en", "id"], help=argparse.SUPPRESS)
    p.add_argument("--update-hook", action="store_true",
                   help="claude-code only: add a session-start hook that shows one line when a newer release exists")
    a = p.parse_args(argv)
    if a.markdown:
        print(agents_markdown(a.markdown))
        return 0
    if a.check:
        return cmd_check(a.project)
    if a.agent == "update":
        return cmd_update(a.project, pull=not a.no_pull)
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
    if a.update_hook:
        if a.agent != "claude-code":
            p.error("--update-hook is for claude-code only")
        cmd = update_hook_command(target)
        result = add_update_hook(Path("~/.claude/settings.json").expanduser(), cmd, a.dry_run)
        print({"added": "Added the update-check hook to ~/.claude/settings.json (a backup was kept beside it).",
               "present": "The update-check hook is already in ~/.claude/settings.json.",
               "dry-run": f"Would add this session-start hook to ~/.claude/settings.json: {cmd}"}[result])
    if a.safety and not a.dry_run:
        print(f"Safety settings written to {write_safety(a.safety)}")
    if not a.dry_run:
        print("Start a new agent session after installing; an already-open session may keep the previous skill instructions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
