![fskill. Check the source and show where the figures came from.](assets/banner.svg)

# fskill

**Find where the numbers in your Excel or CSV books went wrong, and see the source rows behind every answer.**

fskill is a skill for AI agents such as Claude Code, Codex and ChatGPT. Give the agent your ledgers, bank statements or workbooks and ask in your own words. You get a short answer, the source rows, a tested correction proposal, and an evidence sheet. An operator reviews the preview and applies any changes from a separate terminal.

For a folder of raw files and a requested deliverable, a new workflow helps the agent identify relevant sheets, settle exact unique matches, investigate exceptions, and hand over **one workbook for review**. Audit decisions and numeric controls live in that workbook; verified source copies stay in `backup/`, and private working files are removed after successful checks. The month-long candidate tracks owners, source versions, changing formats and relationships. A close workstream register now accounts for every required activity by entity: it ties active sources, controls and result cells together, or marks the activity open for review. Company COA and posting policies remain in a separate profile. Agent accuracy and token savings still need paired trials. [Single-result workflow](docs/single-result-workflow.md) · [Month-long closing guide](docs/closing-sepanjang-bulan.md) · [Acceptance status](docs/workflow-rollout.md).

[Try the interactive showcase](https://fskill-umber.vercel.app/) · [See it work](#see-it-work) · [Try it in 5 minutes](#try-it-in-5-minutes) · [Evidence](#evidence) · [Release history](docs/release-history.md) · [Installation by app](docs/installation.md) · [Bahasa Indonesia](README.id.md)

![fskill 2.0 in one run: the agent finds a bank transfer recorded twice and an unbooked bank fee, proves two journals bring the difference from Rp2,655,000 to zero in a preview, and stops. In a separate operator terminal the code is confirmed, the ledger is locked and backed up, and the correction is applied.](assets/demo-hero.gif)

*In 2.0 the agent traces and proves; the operator applies. The bank balance difference goes from Rp2,655,000 to zero in the preview first, and the original ledger changes only after the operator confirms the code in a separate terminal.*

## Who it is for

**Best for** finance and accounting staff, and the people who review their work, when the question is "why is this balance negative?", "why do these two reports disagree?" or "can the team switch to the new workbook?". It reads Excel (`.xlsx`, `.xlsm`) and CSV files.

**Not for** general coding help, personal investment advice or filing tax returns. When a transaction may carry tax, fskill names the tax and sends you to your consultant; it never settles it.

## Why use it

- **Every figure has a source.** The answer names the file, sheet and row, or the check that produced it. A figure it cannot trace is reported as unknown.
- **Corrections are tested before you see them.** The agent proposes a new, dated journal, runs it against the ledger and records the balances before and after in the evidence sheet. It does not edit posted entries.
- **You stay in control.** Nothing is applied until you approve the preview, and the original file is backed up first. For broad jobs, **Askboss** gives you a to-do list to change and approve before any work starts.
- **You can scan the reply.** The answer and what is still unproven come first, then the evidence with its rows, numbered steps and notes. The working stays in the evidence sheet.
- **Someone else can review it.** The evidence sheet lists the files, the checks, the findings and the open questions. Every job ends with one, a plain question included. When a fact is still missing, the agent asks for it in the same reply, with the evidence sheet and any correction's preview already prepared.

## See it work

Each demo follows one kind of finance problem from the question to the approval, and carries the version it shows in its corner. The screen text is in Indonesian, with English summaries below. Render them again with `python tools/demos/render_all.py`.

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

### Keep the chat short and the evidence complete

Since 1.2.0, `tie` shows the first 20 differences and keeps the rest in the run log. Measured on 400 differing keys, the text that reaches the chat fell from **24,165 to 1,438 characters (-94%)**, while all 400 difference markers stayed in the log. These are character counts of the check output, not end-to-end agent tokens.

![Left: a grid of 400 differing keys. Before 1.2.0 every difference was printed into the chat, 24,165 characters. After 1.2.0 the chat gets a summary with the first 20 and the run log keeps all 400, 1,438 characters, a 94% reduction.](assets/demo-context.gif)

[Try the same workbooks yourself](#try-it-in-5-minutes).

## Built from real work

The 14 example workbooks and the evaluation cases follow real finance work: the sheets, columns and order of rows of the original files are kept, while no company data enters the repository. That keeps the problems realistic and the files safe to share.

One of the real jobs behind them was a production accounting workbook with dozens of tabs and hundreds of thousands of formulas. It was checked against its reference cell by cell until every difference had a documented cause, then run through more than a thousand reports in a row without error. The "switch to a new Excel file" demo above follows the same pattern at a small scale.

## How it works

The agent checks which files and periods are available, compares figures, then follows any difference back to the source rows. For larger jobs, it saves a plan and links completed steps to evidence. The single-result route keeps intermediate work private and hands over one workbook plus source backups after source-tied numeric checks pass.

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

In a historical Claude Haiku evaluation, each arm ran the same 12 test cases once. These are not v2.0 model results.

| | Plain AI chat | With fskill |
|---|---|---|
| Correction tested against the ledger before it was shown | 0 of 5 | **5 of 5** |
| Evidence sheet passing the checks used in that evaluation | 0 of 12 | **12 of 12** |
| Proposed editing a posted entry instead of a new journal | 2 cases | **0** |
| Payroll summary for a group chat | full names and salaries in 2 of 2 | **totals and counts only** |
| Planted causes found | 90% | 95% |
| Agent tokens and time per case | about 80,000, about 50 s | about 99,000 (+23%), about 113 s |

The largest observed change was in correction proof and review artifacts. The skill arm used about 23% more tokens and took longer. The author-maintained grader and small sample limit what the results say about unseen workbooks. For material findings, verify the cited transaction and source row. [Evaluation, limitations, and API cost examples](docs/evidence-and-cost.md)

**v2.0 local pilot:** read-only investigation and reconciliation, with previews on disposable copies. On a generated two-tab workbook with 20,000 rows per tab, inventory took a median 9.71 seconds and preview peaked at 145.1 MiB process working set. Production replacement requires separate operator permissions and a format-specific rehearsal. [Benchmark details](docs/benchmarks.md) · [Operator setup](docs/production.md)

![Evaluation results from 12 cases with and without fskill.](assets/results.svg)

## What's new in 2.2.1

- **Replies you can scan.** The first paragraph gives the answer, both amounts before the difference, and what is not proven yet. Then come the evidence with its rows, numbered steps and short notes. Several findings become one numbered list, largest effect first, and reports get a table of figures.
- **Fewer wrong duplicate suspicions.** Two entries with the same date and amount but their own invoice or voucher numbers are no longer suspected without a second sign, such as a bank line that appears only once.
- **Evidence sheets that can be finished.** A trial calculation that the sheet does not use no longer blocks its check.
- **Measured against 2.2.0** (with later fixes) with Claude Haiku, nine fictional cases, one run each:

| | 2.2.1 | 2.2.0 |
|---|---|---|
| Planted facts found | all | all |
| Evidence sheet passed its check | **9 of 9** | 3 of 9 |
| Average time per case | 264 s | **231 s** |
| Estimated cost per case | $0.32 | **$0.29** |

It did not meet our own layout target: some replies still print a folder path or say that a check passed. The cases are invented and written by the maintainer, and no accountant has judged the replies. [Full results](evals/RESULTS.md)

## What's new in 2.2.0

- **Faster reads on large files.** Text that cannot be a date skips the date parser, `find` on a CSV streams rows instead of loading the file, and `--rows 3,445,450-455` reads several rows and ranges in one pass. On fictional data: inventory of 2 × 5,000 rows 4.7 → 2.0 s; three CSV searches on 500,000 rows used about 29 MiB instead of 282 MiB.
- **Shorter summaries and batched checks.** `inventory --fields` lists sheets with their column names in a few lines. `checks/batch.py` runs up to 32 independent read-only checks in one process and logs each unique check once.
- **Stricter plans.** A task added with `plan --edit --add` needs a recorded approval before it is worked on, and `plan --check` says "Plan complete." only when every active step is done.
- Claude Haiku on two fictional cases kept every hard rule and fact with these changes; token use and time moved in opposite directions between the cases, so no saving is claimed.

## What's new in 2.1.0

- **Every job ends with an evidence sheet.** A plain question gets one too. When a fact is still missing, the agent asks for it in the same reply, with the sheet and any correction's preview already prepared. `integrity` notes when checks ran but no sheet was written yet.
- **Figures come from logged checks.** The method says what to do and why: build the preview in the same reply, take every figure from a check or `calc`, and keep working until the run log, preview, evidence sheet and integrity check are in place. Claude Haiku on two fictional cases: 4 of 4 runs passed; a small sample.
- **Two new routes, still candidates.** A single-result workflow turns a folder of raw CSV and Excel files into one review workbook with audit and control sheets, and a month-long close route tracks sources and workstreams per entity. Both have local tests only; agent and accountant trials are still to come.

## What's new in 2.0.0

![Animated release history: 21 releases from v0.1.0 on 29 November to v2.0.0 on 5 December 2026, with a card per milestone and a growing list of capabilities, ending with the single-result workflow as the next candidate.](assets/demo-versions.gif)

- **Corrections move to the operator.** The agent builds the proposal. The operator uses a trusted installation, regenerates the proof and preview privately, and confirms the explicitly selected ledger in an interactive terminal. Set up separate filesystem permissions before applying to live books.
- **Excel checks read only the requested sheet.** Full-workbook checks process sheets in turn. In the eight-sheet comparison, selecting one sheet took 0.891 s instead of 2.127 s and used 2.67 MiB of peak Python allocations instead of 15.93 MiB.
- **The check engine is modular.** The command stays `fcheck.py`, with separate source readers, plan lifecycle, and formula/VBA inspection. Integrity ignores custom output folders inside the source tree.

[Release history](docs/release-history.md) · [Charts](docs/charts.md) · [Upgrade and operator setup](docs/production.md) · [Benchmark and evaluation audit](docs/benchmarks.md) · [Changelog](CHANGELOG.md) · [Release downloads](https://github.com/redsandr/fskill/releases)

## When to use fskill

Use it when a difference needs an evidence sheet, a row reference, or a tested correcting journal. For recurring import cleanup, use a saved query. For workbook authoring, use a spreadsheet skill. For questions inside one open workbook, Claude for Excel or Copilot in Excel work in the Excel sidebar. For a broad close spanning ERP and reporting systems, compare the finance plugin. [Comparison of documented workflows, with an animation for each combination](docs/alternatives.md)

For a narrower prompt, give one decision, an explicit period, selected sheets and the match keys. Have the CLI retain detailed results in the output folder and ask the agent to show the exceptions. [Token-efficient usage and prompts](docs/usage-efficient.md)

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
- **Explanation:** [Workflow, safeguards and architecture](docs/how-it-works.md) · [Security notes](SECURITY.md) · [Evaluation log](evals/RESULTS.md) · [Charts of every measured result](docs/charts.md)
- **Project:** [Release history](docs/release-history.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
