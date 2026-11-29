# Reconciliation, migration and controls

## Bank, gateway, intercompany and sub-ledger reconciliation

- **Ask:** Which source is independent and approved? Match per transaction, settlement, account or period? Is a difference timing, a fee, an exchange rate, rounding or an error?
- **Look for:** opening and closing balances, value and booking dates, IDs, vendor or counterparty, one-to-one or one-to-many relations, fees, transfers in transit, currency, tolerance, and the age of open items.
- **Done when:** the unexplained difference is within the agreed limit, and timing items have evidence, an expected clearing date and an owner. Equal totals still need matching at the agreed grain: two errors can cancel out. [GAO Green Book](https://www.gao.gov/greenbook)
- Before calling a transaction duplicated or missing, consider the key, the date, the fee and one-to-many patterns.

## Spreadsheet or system migration

- **Ask:** Who owns the reference file and the new system? What does "equal" mean: same outputs, corrected outputs, or both? Which outputs does the next process use?
- **Look for:** mapping, versions, source files, row counts, opening balances, totals and transactions, mappings that do not exist yet, the parallel run, the exception list, backups, and who decides the switch.
- **Done when:** test scope, reruns, evidence for each exception and the roles are clear. Matching outputs prove only the data and tests that were run. The decision to switch comes from the process owner. [ICAEW, Twenty principles for good spreadsheet practice](https://www.icaew.com/technical/technology/excel-community/20-principles-for-good-spreadsheet-practice-2024-edition)

### Example branch: "The old file is heavy. Next month the team moves to the new one."

- First round: find the periods and branches from the file summary yourself. Ask whether the user wants equal outputs, correction of old errors, or both, and who approves the reference and the switch if that is not known.
- If **equal outputs**: settle the reference file's version, the outputs the next process uses, and the month and branch pairs. Ask about transaction-level matching only when the decision or the risk needs that evidence.
- If the goal **includes correction**: ask about the authority of the source first. Each approved difference needs a data reference, a reason and an owner. Only then set the tolerance per kind of difference and the form of the parallel run. Two errors that cancel can make monthly totals look equal, so test at the grain the decision needs.
- The final summary names the evidence for each test limit, the approved exceptions, the state of the source files, what happens if a test fails, and who can approve the switch.

## Controls and audit readiness

- **Ask:** Which controls must exist, and who is the independent reviewer?
- **Look for:** control descriptions, who performs and who reviews, evidence of performance, exceptions and how they were resolved.
- **Done when:** each control has evidence for the period, and the assurance conclusion comes from whoever is authorised to give it. [The IIA, Three Lines Model](https://www.theiia.org/en/content/position-papers/2020/the-iias-three-lines-model-an-update-of-the-three-lines-of-defense/)
