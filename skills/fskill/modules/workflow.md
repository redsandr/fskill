# From raw files to one reviewable workbook

Use for raw files plus a requested result. The goal and earlier approvals set the scope. A review copy does not post to the ledger.

If sources arrive from several owners throughout a month, also read [monthly.md](monthly.md) for versioned intake, cross-source links and the closing handoff.

1. Run `workflow-start <folder> --goal "<result>"`. Read the shortlist; query only needed fields of private `run.json`. Determine entity, period and population from the files. For PDF or another host-reader file, record pages and extracted data privately; an unverified transcription is not an original table. If a material source is missing, state it once and continue other work.
2. Select sheets and keys at the right accounting grain. Use checks for totals, duplicates, balances and row search. `workflow-match` settles unique exact key-and-amount pairs; duplicates, unreadable rows and missing sides remain open. Matching sums alone do not prove transaction identity. Print counts and a few row references; keep details private. Resume with `workflow-status`.
3. Trace open cases through descriptions, dates, references, past postings and the COA. Mark each measured, inferred or open. Do not invent evidence, policy or a posting. Ask only about material choices the files cannot settle; continue other work. Correcting a posted ledger still needs preview and operator approval.
4. Stage the workbook in the run folder. `fskill audit` needs `Source, Action, Reason, Status, Reference` for every material inference and open item. `fskill control` needs `Metric, Expected, Actual, Difference, Source` per required population. Private verification JSON has one original-source and result-table selection per control: `metric, source, sheet, value, where, result_sheet, result_value, result_where` (optional `header_row`, `decimal`, `result_header_row`, `result_decimal`). Use a result work sheet, never a typed control cell. Both sums must match the control. Mark open judgement "for review".
5. Run `workflow-finish --run <run.json> --result <staged workbook> --verify <verification.json>`. It checks inputs, audit, controls and both table sums, makes verified backups, publishes one workbook and removes this run's work. Fix any failed check. Give the user the result path and material open decisions.

Use `--out` if needed. Keep drafts in this run's folder; never delete others' files. Handoff needs a fresh output folder and never silently overwrites a result.
