# Checks

`fcheck.py` runs checks on `.xlsx`, `.xlsm` and `.csv` files. It never writes to the files it reads. Every command except `mask` appends a line to `fskill-output/run-log.jsonl` beside the data: the arguments, the SHA-256 of each input file, the exit code and the full output. That log is what lets `integrity` and the evidence chain work. It needs Python 3.10+ and `openpyxl` for Excel files.

Every command accepts `--json`, `--sheet <name>` (or `file.xlsx::Sheet`), `--header-row <n>` when the header is not detected, `--where COLUMN=VALUE` (use `VALUE*` for a prefix), and `--decimal auto|comma|dot`. In `auto`, `1.234.567` and `1,234,567` both read as thousands, so `1.234` reads as one thousand two hundred thirty-four. Use `--decimal dot` for data where a dot is the decimal mark.

Exit code 0 means nothing found, 1 means findings, 2 means the command could not read the data.

| Command | Finds | Example |
|---|---|---|
| `preflight` | Before any work: Python and openpyxl present, files readable and not open in Excel, `fskill-output/` writable, data not inside a git repository or a synced cloud folder (notes only). Records the hash baseline that `integrity` checks against | `fcheck.py preflight data` |
| `inventory` | Sheets, header row, column types, date range, number of months, column totals, and cells whose text reads like an instruction or an approval (exit code 1 when any is found) | `fcheck.py inventory ledger.xlsx bank.csv` |
| `balance` | Journal entries whose debits and credits differ, and unreadable amounts | `fcheck.py balance gl.xlsx --sheet GL --id "Journal ID" --debit Debit --credit Credit` |
| `tie` | Totals per key that differ between two tables, or keys missing on one side, and the keys that agree with their amount. Give several key columns with commas, such as `Tanggal,Cabang`, to compare per day and branch | `fcheck.py tie --left sales.xlsx::Recap --left-key Branch --left-value Total --right gl.xlsx::GL --right-key Branch --right-value Credit --right-where Account=4*` |
| `negative` | Accounts whose running balance (debit minus credit, in date order) goes below zero, and each account's lowest and closing balance | `fcheck.py negative gl.xlsx --account Account --date Date --debit Debit --credit Credit --accounts 11*` |
| `dupes` | Rows sharing the same values in chosen columns | `fcheck.py dupes gl.xlsx --cols Date,Amount,Description` |
| `mask` | Masked name or number for the evidence sheet | `fcheck.py mask name "Rina Kusuma"` |
| `simulate` | Applies proposed correcting lines to an in-memory copy of the ledger and shows totals and each affected balance before and after; fails if the ledger still does not balance, a watched cash or bank account goes negative, or an account does not exist. A passing run writes `<proposal>.proof.json`, which `evidence --check` requires | `fcheck.py simulate gl.xlsx --sheet GL --proposal fskill-output/proposal-kas.csv --account Akun --debit Debit --credit Kredit --date Tanggal --branch Cabang --watch 11* --coa gl.xlsx::"Daftar Akun"` (with `--date`, watched accounts are checked at the end of every day; with `--coa`, a code missing from the chart fails, while without it a code with no ledger rows is only a note) |
| `find` | Only the rows that match `--text`, `--amount` or `--rows`, with their sheet row numbers and the columns chosen with `--cols`; use it instead of reading a sheet | `fcheck.py find gl.xlsx --sheet GL --amount 250000 --cols "No. Jurnal,Akun,Keterangan"` |
| `preview` | For a proposal that passed `simulate`: writes `fskill-output/<ledger>.preview.xlsx` (or `.csv`), a full copy of the ledger with the proposed rows added and highlighted, keeping formats and filling account names, plus a sheet `fskill changes` with the balances before and after and the approval code. The original is only read | `fcheck.py preview --proposal fskill-output/proposal-kas.csv` |
| `apply` | After the user approves the preview in the conversation: copies the original to `fskill-output/backup/<name>.<date-time>`, then replaces it with the corrected version and checks its totals against the proof. Refuses a wrong code, a missing or edited preview, a proposal or ledger that changed, or a ledger open in Excel. `integrity` accepts a change made this way and names the backup | `fcheck.py apply --proposal fskill-output/proposal-kas.csv --approve CB8566E2` |
| `calc` | Arithmetic with `+ - * /` and brackets, logged so its result can be traced. A result counts only when every operand of 1,000 or more came from a source cell, a check or an earlier `calc` | `fcheck.py calc "300495000 - 294735000" --data data` |
| `integrity` | Source files whose SHA-256 differs from when a command or the first `integrity` run read them, and source files that went missing. `preflight`, or the first `integrity` run, records `fskill-output/sources.sha256.json` | `fcheck.py integrity data` |
| `verify-report` | Every money figure in an evidence sheet (amounts with `Rp`, thousand separators or a scale word) and where it comes from: a source cell, a logged check, a `calc`, a file in `fskill-output/`, or the user *(dari pengguna)*. Exit code 1 while any is untraced; `evidence --check` runs the same trace | `fcheck.py verify-report data/fskill-output/evidence-...md` |
| `scale` | An amount in full digits with its scale word, so juta, miliar or billion are never converted by hand | `fcheck.py scale 5760000` gives `5.760.000 = 5,76 juta` |
| `evidence` | Creates an evidence sheet skeleton with the fixed headings in `<data folder>/fskill-output/` ; `--check <sheet>` fails while an amount cannot be traced (see `verify-report`), a heading is missing or out of order, a section is empty, guidance comments remain, a journal is proposed without a proposal file, or a proposal beside the sheet has no current simulate proof | `fcheck.py evidence data --topic "Selisih kas kecil" --lang id`, then `fcheck.py evidence --check data/fskill-output/evidence-...md` |

## Without Python

Do the same check by hand in a copy of the file, never in the original. Write in the evidence sheet that it was done manually.

- **inventory**: for each sheet, note the header row, the first and last date, the number of rows, and the total of each amount column (`=SUM`).
- **balance**: build a pivot table with the journal ID as rows and the sum of Debit and Credit as values. Add a column `Debit - Credit` and filter it for anything not zero.
- **tie**: make one pivot per table with the same key as rows and the sum of the amount as values. Put them side by side with `XLOOKUP` (or `VLOOKUP`) and a difference column. Keys that return `#N/A` exist on one side only.
- **negative**: filter the ledger to one bank or cash account, sort by date, add a running total `=previous + Debit - Credit`, and look for the first negative value.
- **simulate**: copy the ledger sheet, paste the proposed lines at the bottom, and check that total debit equals total credit and that each affected account's running total ends where you expect.
- **dupes**: add a helper column joining the chosen columns (`=A2&"|"&B2&"|"&C2`) and count it with `COUNTIF`. Counts above 1 are possible duplicates.
