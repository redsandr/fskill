# Installation

[Back to fskill](../README.md) · [Bahasa Indonesia](pemasangan.md)

<a href="#supported-agents"><img src="https://img.shields.io/badge/agents-79%20install%20targets-e9ebe0?style=flat-square&labelColor=171b19" alt="79 agent install targets"></a>

### Requirements

- An AI agent that supports the open Agent Skills format (`SKILL.md`). See [Supported agents](#supported-agents).
- Python 3.10 or newer, with `openpyxl` for Excel files: `pip install openpyxl`.
- Git, or the ZIP of the latest release.

### Install

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py <agent>
```

The installer copies only the skill into the folder your agent reads, and replaces only a folder it installed itself.

| Option | Effect |
|---|---|
| `--list` | Show every supported agent and where it installs |
| `--project <folder>` | Install for one project instead of for your user |
| `--path <folder>` | Install into an exact folder |
| `--safety <folder>` | Also write the Claude Code safety settings into that folder |
| `--dry-run` | Show where it would install, change nothing |
| `--check` | List every fskill install with its version, against the latest release |
| `update` | `git pull`, then refresh every install the installer made (`--no-pull` skips the pull) |
| `--update-hook` | Claude Code only: add a session-start check that shows one line when a newer release exists (`~/.claude/settings.json`; a backup is kept) |

fskill also installs with the open skills CLI, which needs Node.js. It copies only the skill folder, `skills/fskill/`:

```bash
npx skills add redsandr/fskill -a <agent> -g
```

### Platform guides

<details open>
<summary><b>Claude Code</b></summary>

<br>

```bash
python tools/install.py claude-code
python tools/install.py claude-code --safety <folder you work in>
```

Installs to `~/.claude/skills/fskill`. The second command adds the [safety settings](#safety-settings) to the folder you work in. Start Claude Code there and ask a finance question, or type `/fskill`.

On Windows, Claude Code runs shell commands through Git Bash; install [Git for Windows](https://git-scm.com/download/win) if commands fail, and use `py` if `python` is not found.

</details>

<details>
<summary><b>Claude apps (web and desktop)</b></summary>

<br>

```bash
python tools/install.py claude-apps
```

Builds `dist/fskill-<version>.zip`. In Claude, open Settings, Capabilities, Skills, and upload it. Code execution must be on for the checks to run.

</details>

<details>
<summary><b>ChatGPT</b></summary>

<br>

```bash
python tools/install.py chatgpt
```

Builds `dist/fskill-<version>.zip`. In ChatGPT, open Skills, choose Create, then Upload from your computer. Reference: [Skills in ChatGPT](https://help.openai.com/articles/20001066).

</details>

<details>
<summary><b>Codex</b></summary>

<br>

```bash
python tools/install.py codex
```

Installs to `~/.agents/skills/fskill`; with `--project`, to `<repo>/.agents/skills/fskill`. Restart Codex after installing. Reference: [Codex Agent Skills](https://developers.openai.com/codex/skills).

</details>

<details>
<summary><b>Cursor</b></summary>

<br>

```bash
python tools/install.py cursor
```

Installs to `~/.cursor/skills/fskill`; with `--project`, to `<project>/.agents/skills/fskill`. Reference: [Cursor Agent Skills](https://cursor.com/docs/skills).

</details>

<details>
<summary><b>GitHub Copilot</b></summary>

<br>

```bash
python tools/install.py github-copilot
```

Installs to `~/.copilot/skills/fskill`, read by the Copilot CLI and the Copilot coding agent. Copilot also reads `~/.claude/skills/`. Reference: [About Agent Skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills).

</details>

<details>
<summary><b>Gemini CLI</b></summary>

<br>

```bash
python tools/install.py gemini-cli
```

Installs to `~/.gemini/skills/fskill`. Confirm with `gemini skills list`. Reference: [Gemini CLI Agent Skills](https://geminicli.com/docs/cli/skills/).

</details>

<details>
<summary><b>Antigravity</b></summary>

<br>

```bash
python tools/install.py antigravity
```

Installs to `~/.gemini/config/skills/fskill`; with `--project`, to `<workspace>/.agents/skills/fskill`. Use `antigravity-cli` for the command-line edition. Reference: [Antigravity agent skills](https://antigravity.google/docs/skills).

</details>

<details>
<summary><b>OpenCode</b></summary>

<br>

```bash
python tools/install.py opencode
```

Installs to `~/.config/opencode/skills/fskill`; with `--project`, to `<project>/.agents/skills/fskill`.

</details>

<details>
<summary><b>Pi</b></summary>

<br>

```bash
python tools/install.py pi
```

Installs to `~/.agents/skills/fskill`; with `--project`, to `<project>/.agents/skills/fskill`.

</details>

<details>
<summary><b>Hermes Agent</b></summary>

<br>

```bash
python tools/install.py hermes-agent
```

Installs to `~/.hermes/skills/fskill`; with `--project`, to `<project>/.hermes/skills/fskill`. Restart active sessions afterwards.

</details>

<details>
<summary><b>Goose</b></summary>

<br>

```bash
python tools/install.py goose
```

Installs to `~/.config/goose/skills/fskill`; with `--project`, to `<project>/.goose/skills/fskill`.

</details>

<details>
<summary><b>Windsurf</b></summary>

<br>

```bash
python tools/install.py windsurf
```

Installs to `~/.codeium/windsurf/skills/fskill`; with `--project`, to `<project>/.windsurf/skills/fskill`.

</details>

<details>
<summary><b>Kiro CLI</b></summary>

<br>

```bash
python tools/install.py kiro-cli
```

Installs to `~/.kiro/skills/fskill`. For custom Kiro agents, add `"skill://.kiro/skills/**/SKILL.md"` to `resources` in `.kiro/agents/<agent>.json`.

</details>

<details>
<summary><b>Droid (Factory)</b></summary>

<br>

```bash
python tools/install.py droid
```

Installs to `~/.factory/skills/fskill`; with `--project`, to `<project>/.agents/skills/fskill`.

</details>

<details>
<summary><b>Amp, Cline, Kilo Code, Roo Code, Qwen Code, Warp, Zed and others</b></summary>

<br>

```bash
python tools/install.py amp
python tools/install.py cline
python tools/install.py kilo
python tools/install.py roo
python tools/install.py qwen-code
```

Every agent in the table below installs the same way with its id. For an agent not listed, find its skills folder in its documentation and use `--path <skills folder>/fskill`.

</details>

### Supported agents

The installer recognizes 79 agent IDs and their skill folders. This is a count of installation targets, not a claim that the full workflow has been tested on every host.

<details>
<summary><b>All 79 agents and their folders</b></summary>

<br>

<!-- AGENTS_TABLE:start -->
| Agent | Id | User folder | Project folder |
|---|---|---|---|
| AdaL | `adal` | `~/.adal/skills/fskill` | `.adal/skills/fskill` |
| AiderDesk | `aider-desk` | `~/.aider-desk/skills/fskill` | `.aider-desk/skills/fskill` |
| Amp | `amp` | `~/.config/agents/skills/fskill` | `.agents/skills/fskill` |
| Antigravity | `antigravity` | `~/.gemini/config/skills/fskill` | `.agents/skills/fskill` |
| Antigravity CLI | `antigravity-cli` | `~/.gemini/config/skills/fskill` | `.agents/skills/fskill` |
| AstrBot | `astrbot` | `~/.astrbot/data/skills/fskill` | `data/skills/fskill` |
| Augment | `augment` | `~/.augment/skills/fskill` | `.augment/skills/fskill` |
| Autohand Code CLI | `autohand-code` | `~/.autohand/skills/fskill` | `.autohand/skills/fskill` |
| Claude Code | `claude-code` | `~/.claude/skills/fskill` | `.claude/skills/fskill` |
| Cline | `cline` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Code Studio | `codestudio` | `~/.codestudio/skills/fskill` | `.codestudio/skills/fskill` |
| CodeArts Agent | `codearts-agent` | `~/.codeartsdoer/skills/fskill` | `.codeartsdoer/skills/fskill` |
| CodeBuddy | `codebuddy` | `~/.codebuddy/skills/fskill` | `.codebuddy/skills/fskill` |
| Codemaker | `codemaker` | `~/.codemaker/skills/fskill` | `.codemaker/skills/fskill` |
| Codex | `codex` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Command Code | `command-code` | `~/.commandcode/skills/fskill` | `.commandcode/skills/fskill` |
| Continue | `continue` | `~/.continue/skills/fskill` | `.continue/skills/fskill` |
| Cortex Code | `cortex` | `~/.snowflake/cortex/skills/fskill` | `.cortex/skills/fskill` |
| Crush | `crush` | `~/.config/crush/skills/fskill` | `.crush/skills/fskill` |
| Cursor | `cursor` | `~/.cursor/skills/fskill` | `.agents/skills/fskill` |
| Deep Agents | `deepagents` | `~/.deepagents/agent/skills/fskill` | `.agents/skills/fskill` |
| Devin for Terminal | `devin` | `~/.config/devin/skills/fskill` | `.devin/skills/fskill` |
| Dexto | `dexto` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Droid (Factory) | `droid` | `~/.factory/skills/fskill` | `.agents/skills/fskill` |
| Eve | `eve` | project only | `agent/skills/fskill` |
| Firebender | `firebender` | `~/.firebender/skills/fskill` | `.agents/skills/fskill` |
| ForgeCode | `forgecode` | `~/.forge/skills/fskill` | `.forge/skills/fskill` |
| fx | `fx` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Gemini CLI | `gemini-cli` | `~/.gemini/skills/fskill` | `.agents/skills/fskill` |
| GitHub Copilot | `github-copilot` | `~/.copilot/skills/fskill` | `.agents/skills/fskill` |
| Goose | `goose` | `~/.config/goose/skills/fskill` | `.goose/skills/fskill` |
| Grok Build | `grok` | `~/.grok/skills/fskill` | `.grok/skills/fskill` |
| Hermes Agent | `hermes-agent` | `~/.hermes/skills/fskill` | `.hermes/skills/fskill` |
| IBM Bob | `bob` | `~/.bob/skills/fskill` | `.bob/skills/fskill` |
| iFlow CLI | `iflow-cli` | `~/.iflow/skills/fskill` | `.iflow/skills/fskill` |
| inference.sh | `inference-sh` | `~/.inferencesh/skills/fskill` | `.inferencesh/skills/fskill` |
| Jazz | `jazz` | `~/.jazz/skills/fskill` | `.jazz/skills/fskill` |
| Junie | `junie` | `~/.junie/skills/fskill` | `.junie/skills/fskill` |
| Kilo Code | `kilo` | `~/.kilo/skills/fskill` | `.agents/skills/fskill` |
| Kimchi | `kimchi` | `~/.config/kimchi/harness/skills/fskill` | `.kimchi/skills/fskill` |
| Kimi Code CLI | `kimi-code-cli` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Kiro CLI | `kiro-cli` | `~/.kiro/skills/fskill` | `.kiro/skills/fskill` |
| Kode | `kode` | `~/.kode/skills/fskill` | `.kode/skills/fskill` |
| Lingma | `lingma` | `~/.lingma/skills/fskill` | `.lingma/skills/fskill` |
| Loaf | `loaf` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| MCPJam | `mcpjam` | `~/.mcpjam/skills/fskill` | `.mcpjam/skills/fskill` |
| MiniMax Code | `minimax-code` | `~/.minimax/skills/fskill` | `.minimax/skills/fskill` |
| Mistral Vibe | `mistral-vibe` | `~/.vibe/skills/fskill` | `.vibe/skills/fskill` |
| Moxby | `moxby` | `~/.moxby/skills/fskill` | `.moxby/skills/fskill` |
| Mux | `mux` | `~/.mux/skills/fskill` | `.mux/skills/fskill` |
| Neovate | `neovate` | `~/.neovate/skills/fskill` | `.neovate/skills/fskill` |
| Ona | `ona` | `~/.ona/skills/fskill` | `.ona/skills/fskill` |
| OpenClaw | `openclaw` | `~/.openclaw/skills/fskill` | `skills/fskill` |
| OpenCode | `opencode` | `~/.config/opencode/skills/fskill` | `.agents/skills/fskill` |
| OpenHands | `openhands` | `~/.openhands/skills/fskill` | `.openhands/skills/fskill` |
| Pi | `pi` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Pochi | `pochi` | `~/.pochi/skills/fskill` | `.pochi/skills/fskill` |
| Posit Assistant | `posit-assistant` | `~/.posit/assistant/skills/fskill` | `.posit/assistant/skills/fskill` |
| PromptScript | `promptscript` | project only | `.agents/skills/fskill` |
| Qoder | `qoder` | `~/.qoder/skills/fskill` | `.qoder/skills/fskill` |
| Qoder CN | `qoder-cn` | `~/.qoder-cn/skills/fskill` | `.qoder/skills/fskill` |
| Qwen Code | `qwen-code` | `~/.qwen/skills/fskill` | `.qwen/skills/fskill` |
| Reasonix | `reasonix` | `~/.reasonix/skills/fskill` | `.reasonix/skills/fskill` |
| Replit | `replit` | `~/.config/agents/skills/fskill` | `.agents/skills/fskill` |
| Roo Code | `roo` | `~/.roo/skills/fskill` | `.roo/skills/fskill` |
| Rovo Dev | `rovodev` | `~/.rovodev/skills/fskill` | `.rovodev/skills/fskill` |
| Sarvam Code | `sarvam-code` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Tabnine CLI | `tabnine-cli` | `~/.tabnine/agent/skills/fskill` | `.tabnine/agent/skills/fskill` |
| Terramind | `terramind` | `~/.terramind/skills/fskill` | `.terramind/skills/fskill` |
| Tinycloud | `tinycloud` | `~/.tinycloud/skills/fskill` | `.tinycloud/skills/fskill` |
| Trae | `trae` | `~/.trae/skills/fskill` | `.trae/skills/fskill` |
| Trae CN | `trae-cn` | `~/.trae-cn/skills/fskill` | `.trae/skills/fskill` |
| Universal (.agents) | `universal` | `~/.config/agents/skills/fskill` | `.agents/skills/fskill` |
| Warp | `warp` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Windsurf | `windsurf` | `~/.codeium/windsurf/skills/fskill` | `.windsurf/skills/fskill` |
| ZCode | `zcode` | `~/.zcode/skills/fskill` | `.zcode/skills/fskill` |
| Zed | `zed` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Zencoder | `zencoder` | `~/.zencoder/skills/fskill` | `.zencoder/skills/fskill` |
| Zenflow | `zenflow` | `~/.zencoder/skills/fskill` | `.zencoder/skills/fskill` |
<!-- AGENTS_TABLE:end -->

Plus `claude-apps` and `chatgpt`, which build the zip to upload. Short names also work: `copilot`, `hermes`, `kiro`, `qwen`, `factory`, `kimi`.

</details>

### Safety settings

For live corrections or an upgrade from 1.x, follow the [operator setup and upgrade guide](production.md).

For Claude Code, `python tools/install.py claude-code --safety <folder>` writes [templates/claude-settings.json](../templates/claude-settings.json) to `<folder>/.claude/settings.json`. Claude Code then refuses to edit or write Excel files, blocks web access, deleting and `git push`, allows writing only in `fskill-output/`, and asks before running any other Python script. It never overwrites existing settings. Details: [templates/README.md](../templates/README.md).

### Update and uninstall

```bash
python tools/install.py --check
python tools/install.py update
```

`--check` asks GitHub for the latest release. `update` runs `git pull`, refreshes installs made by the installer, and lists installs made another way. With the skills CLI, use `npx skills update -g`. For an uploaded zip, download the new zip, remove the old skill in the app and upload the new one. In Claude Code, `python tools/install.py claude-code --update-hook` adds a session-start check: once a day at most, it shows one line when a newer release exists. Outside a session hook, the skill itself runs `fcheck.py update-check` once per conversation and mentions the same line. Set `FSKILL_NO_UPDATE_CHECK=1` to turn the network check off. To hear about new versions by email, click **Watch**, **Custom**, **Releases** on the repository page. [GitHub releases](https://github.com/redsandr/fskill/releases)

To uninstall, delete the `fskill` folder the installer reported, or run `npx skills remove fskill -g` for an npx install. For uploaded zips, remove the skill in the app. Changes per release: [CHANGELOG.md](../CHANGELOG.md).

### Update notice

fskill can tell you when a newer release exists. It does this in three ways, and each one only prints a line; nothing is installed or changed without your command.

| Where | How it works | Turn it on or off |
|---|---|---|
| The skill itself | Once per conversation, the agent runs `checks/fcheck.py update-check --quiet` and mentions the line once if one is printed | Always on; `FSKILL_NO_UPDATE_CHECK=1` disables it |
| Claude Code session start | `python tools/install.py claude-code --update-hook` adds a `SessionStart` hook that runs the same check when a session begins | Added once; remove the hook entry from `~/.claude/settings.json` to stop it |
| GitHub email | **Watch**, **Custom**, **Releases** on the [repository](https://github.com/redsandr/fskill) | Set on GitHub, per account |

What the check does:

- It asks GitHub for the latest release (`api.github.com/repos/redsandr/fskill/releases/latest`), at most once a day. The answer is kept in `~/.fskill/update-check.json` with the time it was checked.
- The request carries only the repository name and a generic User-Agent. It sends no file names, no data and no personal information.
- If GitHub cannot be reached, nothing is printed and the skill keeps working.
- The line names the new version and the update command for the way you installed (`python tools/install.py update`, `npx skills update -g`, or the zip on the releases page).

Adding the hook changes your Claude Code settings. It keeps every other setting, copies the file to `settings.json.fskill-bak` first, and does not add a second hook if one is already there. Test the check by hand with `python checks/fcheck.py update-check` from the installed skill folder; it prints nothing when you are up to date.

### Troubleshooting

| Problem | What to do |
|---|---|
| The agent does not use the skill | Restart the agent. Run the install command with `--dry-run` to see the folder, and check that `SKILL.md` sits directly inside `fskill/`. Ask for it by name, for example "use fskill". |
| `python` is not recognised (Windows) | Use `py`, or install Python from python.org and tick "Add to PATH". |
| "Reading .xlsx needs openpyxl" | Run `pip install openpyxl` in the same Python the agent uses. |
| The checks never run in ChatGPT or the Claude apps | Turn on code execution for that workspace. |
| "exists and was not installed by this script" | A folder named `fskill` is already there. Remove it, or add `--force` to replace it. |
