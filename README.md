# fskill

**Check your Excel or CSV books with an AI agent and see where the numbers came from.**

Use fskill when a balance looks wrong, two reports disagree, or your team wants to move to a new workbook. Give the agent the files and ask in your own words. You get a short answer, the source rows behind it, and an evidence sheet you can share with a reviewer.

[Watch the demo](#demo-switching-to-a-new-excel-file) · [Try it with sample data](#quick-start) · [Installation by app](docs/installation.md) · [Bahasa Indonesia](README.id.md)

## Demo: Switching to a new Excel file

**Can our team start using the new sales report?** In this fictional case, the new February total for the South branch is **Rp4,330,500 lower**. fskill traces the gap to a sale on 14 February. The team can keep using the old report while it checks the correction.

![Three scenes compare the February totals, trace the difference to the 14 February sale, and show what to check before switching.](assets/migration-en.gif)

[Try this case with the same fictional files](#quick-start).

## What you get back

- **A finding you can check.** For example, receipt KK-017 for Rp250,000 appears on row 18 of the petty cash log and is missing from the ledger.
- **A preview when a correction is needed.** The agent shows the proposed journal and its effect on the balance. In fskill’s correction workflow, the agent asks you to approve the preview before applying it.
- **An evidence sheet.** It records the files, checks, findings and open questions so someone else can review the work.

<details>
<summary>Watch the petty cash example</summary>

![The agent traces a missing petty cash receipt, tests a correcting journal, and waits for approval.](assets/demo.gif)

</details>

## Quick start

**1. Install for your agent.** For Codex, run the commands below with Python 3.10 or newer. For Claude Code, use `claude-code` in place of `codex`. For ChatGPT and other apps, see the [installation guide](docs/installation.md).

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py codex
python -m pip install openpyxl
```

**2. Generate the fictional files.** Run this from the cloned repository.

```bash
python examples/make_example.py migrasi ./fskill-example
```

**3. Ask the agent.** Open or restart it, point it to `fskill-example/migrasi`, and paste the question printed by the command. You can also ask, “Use fskill to compare the old and new sales reports. Where do they differ, and can the team switch yet?”

Try `kas` instead of `migrasi` for the petty cash case. See [all 13 fictional examples and their answer key](examples/README.md).

## How it works

The agent establishes which files and periods it can check, compares the figures, then follows differences back to the source rows. For larger jobs like moving to a new workbook, it saves a plan with a clear finish line and evidence references for completed steps. The agent keeps results, previews and plans in `fskill-output/` next to the data.

In a 12-case evaluation with Claude Haiku and fictional books, the agent checked all five proposed corrections against the ledger and produced evidence sheets for all 12 cases. The [evaluation results](evals/RESULTS.md) include runtime, token use and the limits of the comparison.

The check scripts run locally in the agent’s working environment. Your AI app’s settings govern how it handles the data it sees. See [security and reporting](SECURITY.md).

## Documentation

- [Installation, supported apps and troubleshooting](docs/installation.md)
- [Workflow, safeguards and architecture](docs/how-it-works.md)
- [Check commands and manual Excel equivalents](checks/README.md)
- [Accounting references](references/standards.md)
- [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
