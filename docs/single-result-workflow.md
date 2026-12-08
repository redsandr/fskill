# Single-result workflow

Status: candidate after v2.0.0. The commands are covered by local tests on generated CSV and Excel files. There is no measured claim yet that an agent always chooses the right account or saves tokens on a live close.

The user supplies a folder and a goal. The agent reads a bounded inventory, identifies the relevant population, resolves exact unique matches with deterministic checks, reasons about exceptions, and stages one review workbook. Source files are never replaced by this route.

1. `workflow-start <folder> --goal "reconcile November bank movements"` shows at most twelve likely sheets and records every source's hash and shape in a private `run.json`. Built-in readers cover CSV, XLSX and XLSM; use the host's reader for other formats and retain page or row references.
2. `workflow-match --run <run.json> --left <file::sheet> --right <file::sheet> --left-key <column> --right-key <column> --left-value <column> --right-value <column>` settles only unique exact key-and-amount pairs. For many-to-one bank movements, `workflow-group-candidates` reads a journal's declared group total from its first detail line, checks the full detail sum, and lists unique equal bank amounts for staff review. A candidate is never a posting decision. Duplicate, missing, unreadable and inconsistent groups remain private exceptions. Use a key at the requested transaction grain. Resume with `workflow-status --run <run.json>` rather than reopening all files.
3. Stage the workbook in that run's private folder. It must have a `fskill audit` sheet headed `Source, Action, Reason, Status, Reference`, with material inferences and open decisions, and a `fskill control` sheet headed `Metric, Expected, Actual, Difference, Source`. Each control must show zero difference.
4. Make a private `verification.json` with one source-table and result-table check for every control row:

   ```json
   {"checks": [{"metric": "Bank A November", "source": "C:/example/bank.csv",
     "sheet": "bank", "value": "Debit", "where": ["Account=BANK-A", "Period=2026-11"],
     "result_sheet": "Result", "result_value": "Amount", "result_where": ["Account=BANK-A"]}]}
   ```

   The source must be one of the original run inputs. `sheet` names the worksheet or the CSV stem; `where` and `result_where` may be empty only when all data rows belong in the total. Optional `header_row`, `decimal`, `result_header_row` and `result_decimal` handle nonstandard layouts. Empty selections, unreadable amounts and unequal values fail. The result selection must use a work sheet, not a typed control cell.
5. `workflow-finish --run <run.json> --result <staged.xlsx> --verify <verification.json>` checks the source hashes, audit, controls and sums recalculated from both tables. When a result carries a source worksheet under the same name, every original value and formula must remain intact; proposals go on a separate sheet. The check rejects a zeroed detail line plus an equal new line even if totals still agree. It copies verified source backups, publishes one `HASIL-FSKILL.xlsx` or `.xlsm`, and removes only this run's private work. The output folder must be fresh; an existing result is never overwritten. A failed check retains the private work for correction.

The handoff is one workbook plus `backup/`. Its audit and controls stay inside the workbook. This proves only the populations and source totals that were specified; it does not independently establish the completeness of the whole close, the identity of every grouped transaction, or COA correctness. A review workbook is not approval to replace the original ledger; that remains the operator's separate workflow.
