# From raw files to one reviewable workbook

Use for raw files and a requested result. Earlier approvals set scope. A review copy does not post.

For month-long intake from several owners, read [monthly.md](monthly.md).

1. Run `workflow-start <folder> --goal "<result>"`. Read the shortlist and `run.json`. Identify entity, period and population. Locate PDF pages before extraction; cite them and leave transcription unverified. Name missing material sources once.
2. Choose accounting keys; check totals, duplicates and balances. `workflow-match` settles unique exact key-and-amount pairs; others stay open. If the first journal detail line declares a group total, run `workflow-group-candidates` with bank key/debit and journal key/detail/total columns. It sums details until the total, flags mismatches and adjacent unmarked lines, then lists unique equal totals for **staff review**. Equal amounts do not prove identity, PT, branch, COA or period. Print counts and few references; keep details private. Resume with `workflow-status`.
3. Trace open cases through descriptions, dates, references, postings and COA. Mark each measured, inferred or open. Do not invent evidence or postings. Ask only about choices the files cannot settle. Ledger corrections need preview and approval.
4. Stage the workbook in the run folder. Keep copied source cells and formulas intact; put proposed journals and classifications on separate review sheets. Never zero details or add replacements merely to balance. `fskill audit` requires `Source, Action, Reason, Status, Reference`; `fskill control` requires `Metric, Expected, Actual, Difference, Source`. Private verification JSON selects source and result for each control: `metric, source, sheet, value, where, result_sheet, result_value, result_where` (optional `header_row`, `decimal`, `result_header_row`, `result_decimal`). Add `row_checks` for imported counts and `formula_checks` for formulas; see [checks/README.md](../checks/README.md). Use a result work sheet, not a typed control cell. Both sums must equal the control. Mark open judgements "for review".
5. Run `workflow-finish --run <run.json> --result <staged workbook> --verify <verification.json>`. It checks inputs, audit, controls and sums. Same-name source sheets must retain every value and formula, even when totals agree. Differences block handoff. It backs up sources, publishes one workbook and removes this run's work. Give the result path and open decisions.

Use `--out` if needed. Keep drafts in this run's folder; never delete others' files. Handoff needs a fresh output folder and never silently overwrites a result.

If a cloud-synced file cannot be read, use a byte-verified working copy and cite the original path.
