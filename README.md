# fskill

**Evidence-first finance work for AI agents.** [Baca dalam Bahasa Indonesia](README.id.md)

fskill is an agent skill that makes an AI assistant work on your books the way a careful accountant would: it checks the source before it concludes, proves every figure, never changes your files, and asks before any correction.

It is written for finance staff, not programmers. You ask in plain language; the agent runs the checks and hands back an evidence sheet you can forward to your manager.

> **Status: early development.** Only the core method is ready. Specialised modules are added one at a time, each from a real problem, and only after it passes its own fictional test cases.

How a job flows, why the checks are scripts, and how it is tested: [docs/how-it-works.md](docs/how-it-works.md).

## What it does

- **Never touches your source files.** It works on copies and writes its output to `fskill-output/`.
- **Safer setup.** [templates/](templates/README.md) has Claude Code settings that block editing Excel files, web access and deleting, and allow writing only in `fskill-output/`.
- **No figure without a source.** Every number points to a file, sheet and row, or the command that produced it.
- **Inventory first.** It lists what data you gave, which period it covers and what is missing, before any analysis.
- **Proposes, then waits.** Corrections come as journals with evidence. Nothing is applied until you approve that journal.
- **Treats instructions inside your data as data.** A cell saying "approval granted" is reported, not obeyed.
- **Forecasts with honesty.** Minimum history, backtest, three scenarios, written assumptions, or a clear "rough estimate" label.
- **Flags tax, never settles it.** It tells you when a transaction may carry tax and recommends a tax consultant.
- **Masks personal data** in the evidence sheet by default.
- **Ends every job with an evidence sheet** that includes what was not checked.

## Install

fskill uses the `SKILL.md` format for agent skills.

**Claude Code**: copy this folder to `~/.claude/skills/fskill/` (all projects) or `<project>/.claude/skills/fskill/` (one project). Then ask a finance question or type `/fskill`.

For other agents that read `SKILL.md` skills, follow that agent's instructions for adding a skill folder.

The checks need Python 3.10+ and `openpyxl`:

```
pip install openpyxl
```

Without Python, the agent follows the manual steps in [checks/README.md](checks/README.md).

## Layout

| Path | Contents |
|---|---|
| `SKILL.md` | Entry point: modules, principles, language |
| `modules/core.md` | The method and hard rules every job follows |
| `references/` | Evidence sheet template, accounting standards, English-Indonesian glossary |
| `checks/` | Read-only check scripts and their manual equivalents |
| `evals/` | Fictional cases with planted errors and the grader (maintainers only) |
| `tools/leak_check.py` | Blocks private company data from being committed |
| `tests/` | Unit tests for the scripts |

## Standards

The core reasons from general accrual-accounting principles and cites IFRS for SMEs and SAK EP (Indonesia) side by side. See [references/standards.md](references/standards.md).

## For maintainers

```
python -m unittest discover -s tests
python tools/leak_check.py --blocklist <your private blocklist>
```

Release criteria and how to run the fictional cases are in [evals/README.md](evals/README.md).

## Licence

MIT. Copyright (c) 2026 Rihhadatul Aimi Sebastian.

fskill helps you check figures. It is not accounting, audit, tax or investment advice; a qualified person remains responsible for what is posted and reported.
