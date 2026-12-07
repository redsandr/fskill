# Alternatives to fskill

fskill 2.0 investigates accounting discrepancies in Excel and CSV files. Its evidence sheet records the source files, sheets and rows, the checks run, the findings, and what remains unchecked. When a correction is warranted, the agent drafts a journal proposal as a CSV. A separate operator uses a trusted installation to rerun the simulation, regenerate and review the preview, and confirm the selected ledger in an interactive terminal. The operator keeps the backup and apply receipt. The documented setup uses filesystem permissions to enforce that division of access. [fskill README](../README.md) · [Evidence sheet template](../skills/fskill/references/evidence-sheet.md) · [2.0 operator guide](production.md)

| Alternative | Job | Artifact and review boundary |
| --- | --- | --- |
| Claude for Excel | Work inside an open workbook: ask questions and get answers that link to the cells used, adjust assumptions while keeping formulas intact, find the cause of an error, and build or fill in models across tabs. | Runs as an add-in in the Excel sidebar on the web, Windows and Mac. Anthropic recommends human review before final deliverables and verification for audit-critical calculations; macros and VBA are not supported. [Claude for Excel docs](https://claude.com/docs/office-agents/excel) |
| Microsoft Copilot in Excel | Build and edit workbooks with Excel's own features: formulas across sheets, tables, charts and PivotTables, with edit, plan and chat modes. | Changes are made with built-in Excel features and stay editable. Availability depends on the Microsoft 365 licence and organisation settings. [Copilot in Excel](https://support.microsoft.com/en-us/copilot-excel) |
| Anthropic Finance & Accounting plugin | The closest overlap. Reconcile bank or subledger balances, prepare journals, and support month-end close. The plugin also covers financial statements, variance analysis, and SOX testing. | Outputs include reconciliation workpapers and journal entries with supporting detail for professional review. Teams can supply files or connect financial systems for data access. [Plugin README](https://github.com/anthropics/knowledge-work-plugins/blob/main/finance/README.md) · [Reconciliation skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/finance/skills/reconciliation/SKILL.md) |
| Anthropic `xlsx` skill | Create, edit, clean up, or format spreadsheets. Use it when the deliverable is a workbook with formulas, charts, or documented assumptions. | The workbook is the deliverable. Recalculation checks whether supported formulas evaluate. A formula can still point to the wrong range and return a plausible number. [XLSX skill](https://github.com/anthropics/skills/blob/main/skills/xlsx/SKILL.md) |
| Microsoft Power Query | Import, reshape, and combine recurring exports using steps saved in a refreshable query. | The query records the transformation steps, and its host, such as Excel or Power BI, determines where the transformed data loads. Review the query steps and source mappings when input schemas change. [Microsoft Learn](https://learn.microsoft.com/en-us/power-query/power-query-what-is-power-query) |

## See them work together

Each animation follows one job through two tools and ends with what the team keeps. The other tools are drawn as plain panels, not copies of their interfaces, and only with capabilities their documentation describes. The cases and amounts are the ones used by the other demos. Text in the animations is in Bahasa Indonesia; render them with `python tools/demos/alternatif.py`, or `python tools/demos/alternatif.py en <folder>` for English.

**Claude for Excel explains the open workbook; fskill traces its figures to the other files.**

![Claude for Excel links a recap total to cell C5 and finds the formula intact. fskill ties the old and new workbooks, finds the 14 February sale missing at row 90 of the daily sheet, and builds a preview with no differences. The team keeps the evidence sheet, the preview and the approval code.](../assets/demo-alt-claude-excel.gif)

**Copilot builds the summary with Excel's own features; fskill checks its figures before it goes out.**

![Copilot builds a PivotTable and chart of sales by branch. fskill ties the pivot to the daily sheet, finds that row 90 sits outside the pivot's data range, and the evidence sheet passes its check. After the range is fixed, tie finds no differences.](../assets/demo-alt-copilot.gif)

**fskill finds and proves the difference; the Finance & Accounting plugin prepares the workpapers.**

![fskill ties the bank statement to the ledger and finds a transfer booked twice and an unbooked bank fee. The plugin's reconciliation and journal-entry commands prepare the workpaper and journals for professional review; the journals are tested with fskill simulate before the operator applies the preview.](../assets/demo-alt-finance-plugin.gif)

**Power Query tidies the recurring exports; fskill traces each difference back to the original file.**

![Power Query combines the branch petty cash logs and keeps the source file and row as columns. fskill ties the combined table to the ledger, finds receipt KK-017 at row 18 of the original file, and tests the journal. Next month the query is refreshed and the same checks run.](../assets/demo-alt-power-query.gif)

## How they fit together

For a recurring bank reconciliation, use Power Query to standardize the statement export, then pass the resulting Excel or CSV file to fskill alongside the ledger export. Keep the original statement and transaction references so a reviewer can trace rows after filtering or combining files. If a difference calls for a journal, keep the evidence sheet and the operator's preview with the correction review. For a broader close, the finance plugin's reconciliation and journal workpapers can carry the findings into the team's review process. If the final deliverable needs to be a formatted workbook, use the `xlsx` skill to build that workbook from the reviewed figures and keep the evidence sheet alongside it.

The [fskill evaluation log](../evals/RESULTS.md) includes a plain-agent baseline for the project's own cases. The comparison above uses the tools' documented workflows and outputs. A head-to-head test would be needed to compare their accuracy, time, or cost on the same jobs.
