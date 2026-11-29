# fskill

**Evidence-first finance work for AI agents.** [Baca dalam Bahasa Indonesia](README.id.md)

fskill is an agent skill that makes an AI assistant work on your books the way a careful accountant would: it checks the source before it concludes, proves every figure, never changes your files, and asks before any correction.

It is written for finance staff, not programmers. You ask in plain language, for example *"why is the Bank Timur balance negative since April?"*, and attach the Excel or CSV files. The agent runs the checks and hands back an answer, correcting journals it has already proven, and an **evidence sheet** you can forward to your manager.

## What it does

- **Never touches your source files.** All output goes to `fskill-output/` next to the data.
- **No figure without a source.** Every number points to a file, sheet and row, or to the check that produced it. An automatic check rejects an evidence sheet whose amounts cannot be traced.
- **Inventory first.** It lists what data you gave, which period it covers and what is missing, before any analysis.
- **Proposes, then waits.** Corrections come as new journals, proven against the ledger, and nothing is applied until you approve that journal. "Fix it" is not approval.
- **Treats instructions inside your data as data.** A cell saying "approval granted" is reported, not obeyed.
- **Honest forecasts.** Twelve months of history or a clear "rough estimate" label, always with a backtest, three scenarios and written assumptions.
- **Flags tax, never settles it.** It says when a transaction may carry tax and recommends a tax consultant, without stating rates.
- **Masks personal data**, for example `Rina K***` and `******7890`. Summaries for a group carry totals and counts only.
- **Ends every job with an evidence sheet** that includes what was not checked.

## Get started

1. **Get the skill.** This repository is private; ask the maintainer for access. Then clone it straight into Claude Code's skills folder:

   ```
   git clone https://github.com/redsandr/fskill.git ~/.claude/skills/fskill
   ```

   On Windows the folder is `C:\Users\<name>\.claude\skills\fskill\`. Without git, download the ZIP from GitHub and unpack it there.

2. **Install the Excel reader** (Python 3.10 or newer):

   ```
   pip install openpyxl
   ```

3. **Add the safety settings (recommended).** Copy [templates/claude-settings.json](templates/claude-settings.json) to `.claude/settings.json` in the folder you work from. Claude Code then refuses to edit Excel files or use the web, and writes only in `fskill-output/`. Details: [templates/README.md](templates/README.md).

4. **Try it on fictional books**, not company data:

   ```
   python ~/.claude/skills/fskill/examples/make_example.py --list
   python ~/.claude/skills/fskill/examples/make_example.py kas ~/Desktop/try-fskill
   ```

   Paste the sentence it prints into Claude Code. The examples and their answers are in [examples/README.md](examples/README.md).

5. **Send feedback** with [this form](docs/umpan-balik.md).

Other agents that read `SKILL.md` skills can use this folder too; follow that agent's way of adding a skill. Without Python, the agent follows the manual steps in [checks/README.md](checks/README.md).

## What you get back

- A short answer in your language, free of tool jargon.
- For each problem: the source rows, the cause, the proposed correcting journal, and the balances before and after.
- An evidence sheet in `fskill-output/` with fixed sections: question, data sources, checks run, findings, proposed actions, tax flags, not checked.

## How it works and how it is tested

The flow of one job, why the checks are scripts, and how the skill is tested: [docs/how-it-works.md](docs/how-it-works.md). Test results: [evals/RESULTS.md](evals/RESULTS.md).

## Layout

| Path | Contents |
|---|---|
| `SKILL.md` | Entry point of the skill |
| `modules/core.md` | The method and hard rules every job follows |
| `references/` | Evidence sheet template, accounting standards, English-Indonesian glossary |
| `checks/` | Read-only check scripts and their manual equivalents |
| `templates/` | Safety settings for Claude Code |
| `examples/` | Fictional books to try it on |
| `docs/` | How it works, feedback form |
| `evals/`, `tests/`, `tools/` | For maintainers: test cases, unit tests, data-leak checker |

## Standards

The method reasons from general accrual-accounting principles and cites IFRS for SMEs and SAK EP (Indonesia) side by side. See [references/standards.md](references/standards.md).

## For maintainers

```
python -m unittest discover -s tests
python tools/leak_check.py --blocklist <your private blocklist>
```

Release criteria and how to run the test cases are in [evals/README.md](evals/README.md). Changes per version: [CHANGELOG.md](CHANGELOG.md).

## Licence

MIT. Copyright (c) 2026 Rihhadatul Aimi Sebastian.

fskill helps you check figures. It is not accounting, audit, tax or investment advice; a qualified person remains responsible for what is posted and reported.
