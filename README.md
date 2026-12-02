![fskill. Check the source and show where the figures came from.](assets/banner.svg)

# fskill

**Check your Excel or CSV books with an AI agent and see where the numbers came from.**

Use fskill when a balance looks wrong, two reports disagree, or your team wants to move to a new workbook. Give the agent the files and ask in your own words. You get a short answer, the source rows behind it, and an evidence sheet you can share with a reviewer.

[What's new](#whats-new) · [Watch the demos](#demos) · [Try it with sample data](#quick-start) · [Evaluation](#evaluation) · [Installation by app](docs/installation.md) · [Bahasa Indonesia](README.id.md)

## What's new

In **1.2.0**, checks tell you when they looked at nothing: a source with only a header, or a filter that keeps no rows, now reads as NOTHING TESTED and exits 1. Large results are kept whole in `fskill-output/run-detail/` while the screen shows the first 20 lines, reconciliation compares composite keys exactly, plan edits are saved in one piece, and the installer will not replace its own source. In **1.1.1**, Askboss keeps to that list even when you ask for a quick fix, treats only an explicit "setuju" as approval, and records your edits and approval in the plan. In **1.1.0**, Askboss began handing you a draft to-do list after it reads the files, instead of starting work or asking round after round. Change, remove or add tasks in your own words, then approve; only the approved tasks run. In **1.0.0**, Askboss kept the agreed scope when a close period changed, and the reconciliation check began flagging unreadable amounts.

Each correction preview now has its own approval code. If you have a preview from an earlier version, create a fresh preview and approve it again before applying the correction. [Changelog](CHANGELOG.md#120-2026-12-02) · [Release and installable zip](https://github.com/redsandr/fskill/releases/tag/v1.2.0)

## What you get back

- **A finding you can check.** See the file, sheet, or row behind the answer.
- **A preview when a correction is needed.** The agent shows the proposed journal and its effect on the balance. In fskill’s correction workflow, the agent asks you to approve the preview before applying it.
- **An evidence sheet.** It records the files, checks, findings and open questions so someone else can review the work.
- **Askboss for broad targets.** Say `fskill askboss: …` and the agent reads the files, then gives you a to-do list to change and approve before any work starts. [How it works](docs/how-it-works.md#askboss-a-to-do-list-to-approve-first).

## Demos

The examples use fictional workbooks. The screen text is in Indonesian, with English summaries below. Render them again with `python tools/demos/render_all.py`.

### Askboss: ask before changing anything

“Help me prepare the November close.” Without Askboss, every AI recommendation gets an OK, the file grows to 14 sheets and 2,300 formulas, and its owner no longer understands it. With Askboss, the agent reads the files first and hands over a draft to-do list; nothing is worked on yet. The user removes one task, adds a petty cash check and leaves tax for the consultant, then approves. Only the approved tasks run, one at a time, and the Excel file stays unchanged.

![Two acts: without Askboss the workbook becomes dense and confusing; with Askboss the agent hands over a to-do list, the user edits and approves it, and only approved tasks run while the file stays unchanged.](assets/demo-askboss.gif)

### Find a missing petty cash receipt

Receipt KK-017 for Rp250,000 appears on row 18 of the petty cash log and is missing from the ledger. Watch fskill trace the gap, test a proposed journal and stop for approval.

![The agent traces a missing petty cash receipt, tests a correcting journal, and waits for approval.](assets/demo.gif)

### Get an answer before a meeting

“Please sort out these Excel files. I have a meeting soon.” The demo sets the general advice of an ordinary AI chat beside fskill, which matches the ledger to the cashier report and points to the 14 May sale recorded twice, with both journals. The proposed reversal waits for approval.

![The spreadsheet highlights two identical sales rows. An ordinary AI chat gives general advice, while the fskill terminal names journals JU-0302 and JU-0303 for Rp5,760,000 and waits for approval.](assets/demo-meeting.gif)

### Keep large workbooks out of the chat

The daily sales sheet has 180 rows. fskill shows a summary for each sheet, reports five matching totals and one difference, then opens the source row behind it. The animated **16% to 20%** meter illustrates remaining context in a hypothetical run. See the [evaluation](#evaluation) for measured usage across cases.

![When every row goes into the chat, the illustrative meter drops to 16%. With summaries per sheet and one source row, 20% of the context remains.](assets/demo-context.gif)

### Switching to a new Excel file

“The old workbook is slow. Can the team switch without changing the reported figures?” fskill proposes a finish line and breaks the work into tasks. After staff approve the plan, the agent finds a missing 14 February sale worth Rp4,330,500. The corrected preview matches all six month and branch totals. Staff then record their decision to switch in this example.

![In one terminal, the plan advances from approval through investigation and retesting to the staff decision to switch.](assets/demo-terminal-migration.gif)

[Try the same fictional workbooks](#quick-start).

## How it works

The agent checks which files and periods are available, compares figures, then follows any difference back to the source rows. For larger jobs, it saves a plan and links completed steps to evidence. Results, previews and plans go in `fskill-output/` next to the data. For a broad target whose decisions are not settled yet, ask for Askboss: the agent gives you a to-do list to edit and approve, and runs only the approved tasks. [How Askboss works](docs/how-it-works.md#askboss-a-to-do-list-to-approve-first).

![Workflow from the initial question and source checks to preview, approval, and evidence.](assets/flow.svg)

**Where the safeguards come from.** The method specifies when the agent asks for approval. The check scripts verify figures and proposed changes. Optional Claude Code settings add restrictions at the app level. File handling on other hosts follows their own permissions and settings. [Read the security notes](SECURITY.md).

![Three layers of safeguards: the method, check scripts, and optional host settings.](assets/layers.svg)

## Quick start

**1. Install for your agent.** For Codex, run the commands below with Python 3.10 or newer. For Claude Code, use `claude-code` in place of `codex`. For ChatGPT and other apps, see the [installation guide](docs/installation.md).

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py codex
python -m pip install openpyxl
```

Or, with Node.js, in one line: `npx skills add redsandr/fskill -g`. It installs only the skill and asks which agents to add it to.

**2. Generate the fictional files.** Run this from the cloned repository.

```bash
python examples/make_example.py migrasi ./fskill-example
```

**3. Ask the agent.** Open or restart it, point it to `fskill-example/migrasi`, and paste the question printed by the command. You can also ask, “Use fskill to compare the old and new sales reports. Where do they differ, and can the team switch yet?”

Use `kas` for the petty cash case, `mei` for the meeting demo, or `rekap-rusak` for an incomplete reconciliation. See [all 14 fictional examples and their answer key](examples/README.md).

**Try Askboss.** In the same `fskill-example/migrasi` folder, type `fskill askboss: the team wants to move to the new file next month`. The agent shows a to-do list; reply with changes, such as "remove 5, add a per-branch check", then approve.

## Keep up to date

| You installed with | Check | Update |
|---|---|---|
| `tools/install.py` | `python tools/install.py --check` | `python tools/install.py update` (runs `git pull`, then refreshes every install) |
| `npx skills add` | `npx skills ls -g` | `npx skills update -g` |
| An uploaded zip (ChatGPT, Claude apps) | The version in the skill's description card | Download `fskill-<version>.zip` from [Releases](https://github.com/redsandr/fskill/releases), remove the old skill, upload the new one |

To get an email for each new version, open the [repository](https://github.com/redsandr/fskill), click **Watch**, choose **Custom**, and tick **Releases**. What changed is in the [changelog](CHANGELOG.md). Restart the agent after an update.

## Evaluation

In a comparison on 12 fictional cases with Claude Haiku, fskill checked all five proposed corrections against the ledger and produced evidence sheets for all 12 cases. Total agent token use was about 23% higher in that comparison. The evaluation notes include a separate Codex pilot for Askboss and describe what the pilot could measure. [Evaluation notes](evals/RESULTS.md)

![Evaluation results from 12 fictional cases with and without fskill.](assets/results.svg)

## Architecture

<details>
<summary>See the parts behind the workflow</summary>

The skill tells the agent when to use the method. The check scripts run the comparisons, and the output folder holds results and previews for later review. The host restrictions shown in the diagram refer to the optional Claude Code settings.

![How the skill, method, check engine, output folder, and host settings fit together.](assets/architecture.svg)

[Read the architecture guide](docs/how-it-works.md#architecture).

</details>

## Documentation

- [Installation, supported apps and troubleshooting](docs/installation.md)
- [Workflow, safeguards and architecture](docs/how-it-works.md)
- [Check commands and manual Excel equivalents](skills/fskill/checks/README.md)
- [Accounting references](skills/fskill/references/standards.md)
- [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
