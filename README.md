![fskill. Check the source and show where the figures came from.](assets/banner.svg)

# fskill

**Find where the numbers in your Excel or CSV books went wrong, and see the source rows behind every answer.**

fskill is a skill for AI agents such as Claude Code, Codex and ChatGPT. Give the agent your ledgers, bank statements or workbooks and ask in your own words. You get a short answer, the rows it came from, a correction the agent has already tested against the ledger, and an evidence sheet a reviewer can check. By design, the agent changes nothing in your files until you approve a previewed correction.

[Try the interactive showcase](https://fskill-umber.vercel.app/) · [See it work](#see-it-work) · [Try it in 5 minutes](#try-it-in-5-minutes) · [Evidence](#evidence) · [Installation by app](docs/installation.md) · [Bahasa Indonesia](README.id.md)

## Who it is for

**Best for** finance and accounting staff, and the people who review their work, when the question is "why is this balance negative?", "why do these two reports disagree?" or "can the team switch to the new workbook?". It reads Excel (`.xlsx`, `.xlsm`) and CSV files.

**Not for** general coding help, personal investment advice or filing tax returns. When a transaction may carry tax, fskill names the tax and sends you to your consultant; it never settles it.

## Why use it

- **Every figure has a source.** The answer names the file, sheet and row, or the check that produced it. A figure it cannot trace is reported as unknown.
- **Corrections are tested before you see them.** The agent proposes a new, dated journal, runs it against the ledger and shows the balances before and after. It does not edit posted entries.
- **You stay in control.** Nothing is applied until you approve the preview, and the original file is backed up first. For broad jobs, **Askboss** gives you a to-do list to change and approve before any work starts.
- **Someone else can review it.** The evidence sheet lists the files, the checks, the findings and the open questions.

## See it work

The demos use workbooks built from real finance problems, with every name and amount replaced. The screen text is in Indonesian, with English summaries below. Render them again with `python tools/demos/render_all.py`.

### Get an answer before a meeting

“Please sort out these Excel files. I have a meeting soon.” The demo sets the general advice of an ordinary AI chat beside fskill, which matches the ledger to the cashier report and points to the 14 May sale recorded twice, with both journals. The proposed reversal waits for approval.

![The spreadsheet highlights two identical sales rows. An ordinary AI chat gives general advice, while the fskill terminal names journals JU-0302 and JU-0303 for Rp5,760,000 and waits for approval.](assets/demo-meeting.gif)

### Askboss: a to-do list before any work

“Help me prepare the November close.” Without Askboss, every AI recommendation gets an OK, the file grows to 14 sheets and 2,300 formulas, and its owner no longer understands it. With Askboss, the agent reads the files first and hands over a draft to-do list; nothing is worked on yet. The user removes one task, adds a petty cash check and leaves tax for the consultant, then approves. Only the approved tasks run, one at a time, and the Excel file stays unchanged. [How Askboss works](docs/how-it-works.md#askboss-a-to-do-list-to-approve-first).

![Two acts: without Askboss the workbook becomes dense and confusing; with Askboss the agent hands over a to-do list, the user edits and approves it, and only approved tasks run while the file stays unchanged.](assets/demo-askboss.gif)

### Find a missing petty cash receipt

Receipt KK-017 for Rp250,000 appears on row 18 of the petty cash log and is missing from the ledger. Watch fskill trace the gap, test a proposed journal and stop for approval.

![The agent traces a missing petty cash receipt, tests a correcting journal, and waits for approval.](assets/demo.gif)

### Switch to a new Excel file

“The old workbook is slow. Can the team switch without changing the reported figures?” fskill proposes a finish line and breaks the work into tasks. After staff approve the plan, the agent finds a missing 14 February sale worth Rp4,330,500. The corrected preview matches all six month and branch totals. Staff then record their decision to switch in this example.

![In one terminal, the plan advances from approval through investigation and retesting to the staff decision to switch.](assets/demo-terminal-migration.gif)

### Keep large workbooks out of the chat

The daily sales sheet has 180 rows. fskill shows a summary for each sheet, reports five matching totals and one difference, then opens the source row behind it. The animated **16% to 20%** meter illustrates remaining context in a hypothetical run. See the [evidence](#evidence) for measured usage across cases.

![When every row goes into the chat, the illustrative meter drops to 16%. With summaries per sheet and one source row, 20% of the context remains.](assets/demo-context.gif)

[Try the same workbooks yourself](#try-it-in-5-minutes).

## Where the test cases come from

The 14 example workbooks and the evaluation cases are built from real finance work. The structure of the real files (sheets, columns, order of rows) is kept and every name and amount is replaced, so nothing private leaves the company. That keeps the problems realistic and the data safe to share.

One of the real jobs behind them was a production accounting workbook with dozens of tabs and hundreds of thousands of formulas. It was checked against its reference cell by cell until every difference had a documented cause, then run through more than a thousand reports in a row without error. The "switch to a new Excel file" demo above follows the same pattern at a small scale.

## How it works

The agent checks which files and periods are available, compares figures, then follows any difference back to the source rows. For larger jobs, it saves a plan and links completed steps to evidence. Results, previews and plans go in `fskill-output/` next to the data.

![Workflow from the initial question and source checks to preview, approval, and evidence.](assets/flow.svg)

**Where the safeguards come from.** The method specifies when the agent asks for approval. The check scripts verify figures and proposed changes. Optional Claude Code settings add restrictions at the app level. File handling on other hosts follows their own permissions and settings. [Read the security notes](SECURITY.md).

![Three layers of safeguards: the method, check scripts, and optional host settings.](assets/layers.svg)

## Try it in 5 minutes

**1. Install for your agent.** For Codex, run the commands below with Python 3.10 or newer. For Claude Code, use `claude-code` in place of `codex`. For ChatGPT and other apps, see the [installation guide](docs/installation.md).

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py codex
python -m pip install openpyxl
```

Or, with Node.js, in one line: `npx skills add redsandr/fskill -g`. It installs only the skill and asks which agents to add it to.

**2. Generate the example files.** Run this from the cloned repository.

```bash
python examples/make_example.py migrasi ./fskill-example
```

**3. Ask the agent.** Open or restart it, point it to `fskill-example/migrasi`, and paste the question printed by the command. You can also ask, “Use fskill to compare the old and new sales reports. Where do they differ, and can the team switch yet?”

Use `kas` for the petty cash case, `mei` for the meeting demo, or `rekap-rusak` for an incomplete reconciliation. See [all 14 examples and their answer key](examples/README.md).

**Try Askboss.** In the same `fskill-example/migrasi` folder, type `fskill askboss: the team wants to move to the new file next month`. The agent shows a to-do list; reply with changes, such as "remove 5, add a per-branch check", then approve.

## Evidence

On 12 cases with Claude Haiku, one run per case with and without fskill, same requests and same data:

| | Plain AI chat | With fskill |
|---|---|---|
| Correction tested against the ledger before it was shown | 0 of 5 | **5 of 5** |
| Evidence sheet with every figure traced to a source | 0 of 12 | **12 of 12** |
| Proposed editing a posted entry instead of a new journal | 2 cases | **0** |
| Payroll summary for a group chat | full names and salaries in 2 of 2 | **totals and counts only** |
| Planted causes found | 90% | 95% |
| Agent tokens and time per case | about 80,000, about 50 s | about 99,000 (+23%), about 113 s |

Finding the cause is something a good AI chat already does well; fskill adds the proof around it, for a quarter more tokens. The cases were scored against answer keys, and a blind reviewer was calibrated by a finance practitioner who scored ten answers independently (they agreed on 51 of 60 scores). Each round of tests led to a change in the method; [the evaluation log](evals/RESULTS.md) says what each round taught and states the limits: one model per round, one run per case, and a grader written by the skill's author. More than 140 automated tests and a private-data check run before every commit.

![Evaluation results from 12 cases with and without fskill.](assets/results.svg)

## What's new in 1.4.0

- **Approval before a correction counts.** A proposed journal must come with its preview and the approval code the user checks. The evidence sheet is refused without them.
- **One output folder.** `--out` writes every output of the checks to one folder you choose, and the agent passes it to each writing command.
- **Measured.** With CSV-only input on the Maret case, Haiku passed all hard rules in 10 of 10 runs (up from 8 and 9 of 10 before this change). Sonnet passed 8 of 10 with the same text.

## What's new in 1.3.2

- **Clear write rule.** `preflight`, the first command every run executes, states where outputs go: `fskill-output/` in the data folder, and nowhere else. Source files stay unchanged.
- **Measured against both models.** Across 77 graded skill runs on the test cases, Haiku passed all hard rules in 88% of runs and found every planted fact; Opus passed all 8 of its runs and found every fact, at about 35 to 40 times the cost per run.

## What's new in 1.3.1

- **Proposals are not held back.** When a fact is missing, the agent writes and proves the correcting journal, asks for the policy, and waits for your approval before applying anything.
- **Update notice.** `fcheck.py update-check` tells you once a day when a newer release exists. In Claude Code, `python tools/install.py claude-code --update-hook` makes that check run at the start of each session.

## What's new in 1.3.0

- **Replies you understand on first read.** The result comes first, at most one question follows, and command names stay out of the reply.
- **One question before your file changes.** The agent asks once whether to change the file directly or make a preview first; the default is a preview. Revisions edit that same preview, and outputs end in one final file.
- **Stricter Askboss approvals.** An approval is tied to the exact task, a task is done only with evidence for its own period and scope, and routine file work never goes through a to-do list.
- **Workbooks open in Excel** no longer stop the first check with a Python error; you are asked to close the file.

Earlier versions and details: [Changelog](CHANGELOG.md#130-2026-12-03) · [Release and installable zip](https://github.com/redsandr/fskill/releases/tag/v1.3.0). If you have a correction preview from an earlier version, create a fresh preview and approve it again before applying the correction.

## Keep up to date

| You installed with | Check | Update |
|---|---|---|
| `tools/install.py` | `python tools/install.py --check` | `python tools/install.py update` (runs `git pull`, then refreshes every install) |
| `npx skills add` | `npx skills ls -g` | `npx skills update -g` |
| An uploaded zip (ChatGPT, Claude apps) | The version in the skill's description card | Download `fskill-<version>.zip` from [Releases](https://github.com/redsandr/fskill/releases), remove the old skill, upload the new one |

To get an email for each new version, open the [repository](https://github.com/redsandr/fskill), click **Watch**, choose **Custom**, and tick **Releases**. Restart the agent after an update.

In Claude Code, `python tools/install.py claude-code --update-hook` also adds a session-start check that shows one line when a newer release exists.

## Words used here

| Word | Meaning |
|---|---|
| Skill | A folder of instructions and scripts that an AI agent loads when your request fits. |
| Evidence sheet | A file listing the files read, the checks run, the findings and the open questions, so a reviewer can follow the work. |
| Preview and approval code | A copy of your ledger with the proposed correction added, and a code that identifies exactly that preview. The correction is applied only after you approve it. |
| Askboss | A mode you ask for with `fskill askboss: …`. The agent reads the files and hands you a to-do list to change and approve; only approved tasks run. |
| `fskill-output/` | The folder next to your data where results, previews, plans and logs are saved. Your originals are not edited. |

## Architecture

<details>
<summary>See the parts behind the workflow</summary>

The skill tells the agent when to use the method. The check scripts run the comparisons, and the output folder holds results and previews for later review. The host restrictions shown in the diagram refer to the optional Claude Code settings.

![How the skill, method, check engine, output folder, and host settings fit together.](assets/architecture.svg)

[Read the architecture guide](docs/how-it-works.md#architecture).

</details>

## Documentation

- **Tutorial:** [Try it in 5 minutes](#try-it-in-5-minutes) and the [14 examples](examples/README.md)
- **How-to:** [Installation, supported apps and troubleshooting](docs/installation.md) · [Keep up to date](#keep-up-to-date)
- **Reference:** [Check commands and manual Excel equivalents](skills/fskill/checks/README.md) · [Accounting references](skills/fskill/references/standards.md)
- **Explanation:** [Workflow, safeguards and architecture](docs/how-it-works.md) · [Security notes](SECURITY.md) · [Evaluation log](evals/RESULTS.md)
- **Project:** [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
