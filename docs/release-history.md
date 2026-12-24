# Release history

fskill went from its first tester build to 2.0.0 in seven days: 21 tagged releases between 29 November and 5 December 2026. This page groups them into milestones. The [changelog](../CHANGELOG.md) has every detail; [Bahasa Indonesia](riwayat-versi.md).

![Animated release history: 21 releases from v0.1.0 to v2.0.0, a card per milestone and a growing list of capabilities.](../assets/demo-versions.gif)

![Step chart of cumulative releases. Fifteen tags on 29 and 30 November build the method, Askboss and the to-do list; 1.2.0 to 2.0.0 follow between 2 and 5 December.](../assets/charts/releases.svg)

## Milestones

| Version | Date | What changed for users | Demo or chart |
|---|---|---|---|
| **0.1 – 0.2** | 29 Nov | Core method with nine hard rules and eight steps; 13 read-only checks; a run log that ties every amount to a source cell or a logged check; installer for many agents. | — |
| **0.3 – 0.4** | 29 Nov | Preview first: a full `.preview.xlsx` copy with balances before and after and an approval code; a backup before any change to a source. | [Petty cash demo](../assets/demo.gif) |
| **0.5 – 0.7** | 29 Nov | Step 0 turns a target into a plan with a measurable finish line; `inventory --brief`, `find` and a short `tie` keep files out of the chat; VBA read straight from the file. | [Migration demo](../assets/demo-terminal-migration.gif) |
| **0.8 – 0.9** | 29 Nov | Askboss, started only by the user's own request; animated demos; `npx skills add redsandr/fskill -g`. | [Askboss demo](../assets/demo-askboss.gif) |
| **1.0 – 1.1** | 29 – 30 Nov | Each preview gets its own approval code bound to the simulation proof; Askboss hands over a to-do list to change and approve; `plan --edit`. | [How Askboss works](how-it-works.md#askboss-a-to-do-list-to-approve-first) |
| **1.2** | 2 Dec | `NOTHING TESTED` when no row was read; large results kept whole; `tie` shows 20 differences and logs the rest. | [Context demo](../assets/demo-context.gif) · [chart](charts.md#chat-output) |
| **1.3** | 3 – 5 Dec | Approvals bound to each task's wording, owner and target; shorter replies with one question; a one-line notice for new releases. | [Charts](charts.md#repeated-case) |
| **1.4** | 5 Dec | `evidence --check` refuses a proposal without its preview and code; `--out` sends every output to one folder. Haiku: 10 of 10 runs kept every hard rule. | [Repeated case](charts.md#repeated-case) |
| **2.0** | 5 Dec | The operator applies corrections from a separate terminal with a lock, a verified backup and a receipt; Excel checks read only the requested sheet; modular check engine. | [Hero demo](../assets/demo-hero.gif) · [Readers](charts.md#readers) |
| **2.1** | 19 Dec | Every job, a plain question included, ends with an evidence sheet, and a pending fact becomes a question in the same reply with the preview ready; `integrity` notes checks that ran without a sheet. Adds a single-result workflow (raw files to one review workbook) and a month-long close route, both still to be trialled with agents and accountants. | [Guide](single-result-workflow.md) · [Status](workflow-rollout.md) |
| **2.2** | 20 Dec | Faster reads on large files (date filter, streamed CSV search, several row ranges in one pass), `inventory --fields`, batched read-only checks, and stricter plan approval and completion messages. | [Changelog](../CHANGELOG.md) |
| **2.2.1** | 25 Dec | Replies in a fixed order that can be scanned, no duplicate suspicion from equal date and amount alone, and evidence sheets no longer blocked by unused trial calculations. About 11% more cost than 2.2.0 in nine fictional cases. | [Results](../evals/RESULTS.md) |

## How the demos follow the versions

Every demo is drawn by a script in [`tools/demos/`](../tools/demos) and prints the skill version from `skills/fskill/SKILL.md` in its top corner, so a GIF always shows which release it describes. After a release, run:

```text
python tools/demos/render_all.py
python tools/charts.py
```

The first renders every GIF in `assets/`; the second redraws the charts in `assets/charts/` from the figures in the docs. To add a milestone to the release animation, add one entry to `MILESTONES` in [`tools/demos/versi.py`](../tools/demos/versi.py) and one row to the table above.
