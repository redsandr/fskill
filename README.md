![fskill. Check the source and show where the figures came from.](assets/banner.svg)

# fskill

**Find where the numbers in your Excel or CSV books went wrong, and see the source rows behind every answer.**

![What fskill is for and how to use it: six kinds of finance questions, one install command, a question in plain words, then the answer with its rows, a fix tested on a copy and an evidence sheet.](assets/demo-start.gif)

fskill is a skill for AI agents such as Claude Code, Codex and ChatGPT. Give the agent your ledgers, bank statements or workbooks and ask in your own words. You get a short answer, the source rows, a correction tested on a copy, and an evidence sheet.

[Try the interactive showcase](https://fskill-umber.vercel.app/) · [Try it in 5 minutes](#try-it-in-5-minutes) · [See it work](#see-it-work) · [Evidence](#evidence) · [Installation by app](docs/installation.md) · [Bahasa Indonesia](README.id.md)

## Who it is for

**Best for** finance and accounting staff, and the people who review their work. Typical questions: "why is this balance negative?", "why do these two reports disagree?", "can the team switch to the new workbook?". It reads Excel (`.xlsx`, `.xlsm`) and CSV files.

**Not for** general coding, personal investment advice or filing tax returns. When a transaction may carry tax, fskill names the tax and sends you to your consultant.

## Why use it

- **Figures lead back to a source.** The answer names the file, sheet and row, or the check that produced the figure. What cannot be traced is reported as unknown.
- **Corrections are tested first.** The agent proposes a new journal and shows the balances before and after. It does not edit posted entries.
- **You stay in control.** You approve a preview, and an operator applies it from a separate terminal after a backup.
- **Others can review it.** The evidence sheet lists the files, checks, findings and open questions.

## Try it in 5 minutes

**1. Install.** You need Python 3.10 or newer. For Claude Code, use `claude-code` in place of `codex`. For ChatGPT and other apps, see the [installation guide](docs/installation.md).

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py codex
python -m pip install openpyxl
```

Or, with Node.js, install only the skill: `npx skills add redsandr/fskill -g`

**2. Make the example files.** Run this from the cloned repository.

```bash
python examples/make_example.py migrasi ./fskill-example
```

**3. Ask the agent.** Restart it, point it to `fskill-example/migrasi`, and ask: “Use fskill to compare the old and new sales reports. Where do they differ, and can the team switch yet?”

There are [14 examples with an answer key](examples/README.md). To start from a to-do list instead, type `fskill askboss: the team wants to move to the new file next month`.

## See it work

Each demo takes one finance problem from the question to the result, in about 20 seconds.

### Find why the bank and the books differ

![The bank shows Rp182,345,000 and the ledger Rp185,000,000. fskill finds a transfer recorded twice and a missing bank fee, tests the fix on a copy until the difference is zero, and waits. The ledger changes only after a person approves and applies it.](assets/demo-hero.gif)

### Get an answer before a meeting

![The same question gets general advice from an ordinary AI chat. fskill answers that May sales are Rp5,760,000 too high and shows journals JU-0302 and JU-0303.](assets/demo-meeting.gif)

### Askboss: a to-do list before any work

You change and approve the list first. Only the approved tasks run. [How Askboss works](docs/how-it-works.md#askboss-a-to-do-list-to-approve-first)

![A request becomes a draft to-do list. The user drops one task, adds another and approves; only the approved tasks are ticked off.](assets/demo-askboss.gif)

### Find a missing petty cash receipt

![Each receipt is matched to the ledger. KK-017 is not there, so fskill drafts the missing entry, tests it on a copy and waits for approval.](assets/demo.gif)

### Switch to a new Excel file

![Six monthly totals are compared between the old and new workbooks. Five match. fskill finds the missing sale on row 90, all six match on a copy, and the team decides to switch.](assets/demo-terminal-migration.gif)

### Keep the chat short and the evidence complete

![Before 1.2.0, 400 differences put 24,165 characters in the chat. Now a summary takes 1,438, and all 400 stay in the log.](assets/demo-context.gif)

## How it works

The agent checks which files and periods are available, compares the figures, and follows each difference back to its source rows.

![Workflow from the initial question and source checks to preview, approval, and evidence.](assets/flow.svg)

The method says when to ask for approval, the scripts check the figures, and optional Claude Code settings add restrictions. Other apps follow their own permissions. [Security notes](SECURITY.md)

![Three layers of safeguards: the method, check scripts, and optional host settings.](assets/layers.svg)

The examples and test cases keep the structure of real finance files, with every name and figure replaced. One of them follows a production workbook with hundreds of thousands of formulas, checked against its reference until every difference had a documented cause.

## Evidence

All cases below are invented and were run with Claude Haiku. No accountant has judged the answers, so check the cited rows before you rely on a material finding.

### Against a plain AI chat

An early version of fskill, 12 cases, one run each:

| | Plain AI chat | With fskill |
|---|---|---|
| Correction tested against the ledger first | 0 of 5 | **5 of 5** |
| Evidence sheet passing the checks of that time | 0 of 12 | **12 of 12** |
| Planted causes found | 90% | 95% |
| Tokens and time per case | **about 80,000, 50 s** | about 99,000, 113 s |

![Evaluation results from 12 cases with and without fskill.](assets/results.svg)

[Evaluation, limits and cost](docs/evidence-and-cost.md)

### Against other finance skills

The same 22 cases for each skill, one answer per case, 24 December 2026:

| | fskill 2.2.0 | Anthropic finance plugin | `month-end-close` |
|---|---|---|---|
| Problems found | 60 of 62 | 59 of 62 | 61 of 62 |
| False findings | 0 | 0 | 0 |
| Average time per case | 126 s | **52 s** | 60 s |
| Estimated cost, 22 cases | $1.98 | $0.63 | **$0.59** |
| Chosen as best by one reader, names hidden | 5 | 9 | 8 |

**fskill was not more accurate, took more than twice as long and cost about three times as much.** Its evidence sheets and previews were not part of the comparison, and 2.2.1 has not been compared with these skills. [Full results](evals/RESULTS.md#twenty-two-cases-against-two-other-finance-skills-blind-choice-24-december-2026) · [When another tool fits better](docs/alternatives.md)

## Known limits

- **A ledger that ends with a total row** (`Jumlah`, `Total`) is counted twice when a correction is tested, and the preview fails if that total is a formula. Until this is fixed, work on a copy without the total row. [Details](docs/production.md#known-limit-a-ledger-that-ends-with-a-total-row)

## What's new in 2.2.1

- **Replies you can scan:** the answer and what is not proven come first, then the evidence and numbered steps.
- **Fewer wrong duplicate suspicions:** the same date and amount alone are no longer enough.
- **Evidence sheets that can be finished:** in nine cases 9 of 9 passed their check, against 3 of 9 for 2.2.0, at about 14% more time and 11% more cost. Some replies still miss our own layout target. [Results of every test, later ones included](evals/RESULTS.md)

![What each group of releases added, from 0.1 on 29 November to 2.2.1 on 25 December 2026.](assets/demo-versions.gif)

[Older versions](docs/release-history.md) · [Changelog](CHANGELOG.md) · [Downloads](https://github.com/redsandr/fskill/releases)

## Still experimental

Two routes for larger jobs have local tests only. [Status](docs/workflow-rollout.md)

- **[One workbook from a folder of raw files](docs/single-result-workflow.md)**, with its audit trail and number checks inside.
- **[A close that runs all month](docs/closing-sepanjang-bulan.md)** (guide in Indonesian), with sources and open activities per entity.

## Keep up to date

- **Installed with `tools/install.py`:** `python tools/install.py update`
- **Installed with `npx skills`:** `npx skills update -g`
- **Uploaded as a zip:** remove the old skill and upload the new one from [Releases](https://github.com/redsandr/fskill/releases)

Restart the agent afterwards. [Check your version and get notified](docs/installation.md#update-notice)

<details>
<summary><b>Words used here</b></summary>

| Word | Meaning |
|---|---|
| Skill | Instructions and scripts that an AI agent loads when your request fits. |
| Evidence sheet | The files read, checks run, findings and open questions, in one file for a reviewer. |
| Preview and approval code | A copy of your ledger with the proposed correction, and a code for exactly that copy. |
| Askboss | A mode that hands you a to-do list to change and approve before any work. |
| `fskill-output/` | The folder next to your data for results, previews and logs. |

</details>

<details>
<summary><b>Architecture</b></summary>

![How the skill, method, check engine, output folder, and host settings fit together.](assets/architecture.svg)

[Read the architecture guide](docs/how-it-works.md#architecture).

</details>

## Documentation

- **Use it:** [Installation](docs/installation.md) · [Examples](examples/README.md) · [Prompts that save tokens](docs/usage-efficient.md) · [Operator setup](docs/production.md)
- **Look it up:** [Check commands](skills/fskill/checks/README.md) · [Accounting references](skills/fskill/references/standards.md) · [How it works](docs/how-it-works.md)
- **Judge it:** [Test results](evals/RESULTS.md) · [Charts](docs/charts.md) · [Speed and memory](docs/benchmarks.md) · [Security](SECURITY.md)
- **Take part:** [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
