# Upgrade to fskill 2.0 and prepare a production workspace

## Upgrade

1. Update the agent's skill and the operator's trusted copy together. For ZIP installations, replace the whole skill so the check modules stay on the same version.
2. Merge the updated [Claude Code permission template](../templates/claude-settings.json) into existing settings if you use it. An update of the skill alone does not replace your host permissions.
3. Replace any unattended calls to `apply` with the operator handoff below. Generate fresh proof and previews with the operator's installed version before a live replacement. Keep earlier receipts and backups for your audit trail.

## Give the two roles different permissions

| Role | Source ledgers | Working files |
|---|---|---|
| Agent | Read | Write to its own output folder |
| Operator | Read and replace | Write to a private working folder and retain backups and receipts |

Enforce these permissions at the operating system or sandbox boundary. On Windows, verify directory permissions and inherited delete and rename rights. Keep the operator's Python installation, fskill copy, and artifacts outside the agent's write scope. Use a local filesystem for replacements and exclude other writers, including Excel and sync clients, during the change.

## Run the first correction on a disposable ledger

Have the agent produce a proposal CSV. From the operator's account, copy that CSV into a private output directory and choose the source, sheet, and columns. The example uses an Excel ledger with an `Akun`, `Debit`, and `Kredit` column. Adjust these paths for your setup and create the private directory first.

```text
python checks/fcheck.py --out private-output integrity books
python checks/fcheck.py --out private-output simulate books/ledger.xlsx --sheet GL --account Akun --debit Debit --credit Kredit --proposal private-output/proposal-case.csv
python checks/fcheck.py --out private-output preview --proposal private-output/proposal-case.csv
python checks/fcheck.py --out private-output apply --ledger books/ledger.xlsx --proposal private-output/proposal-case.csv --approve PREVIEW_CODE
python checks/fcheck.py --out private-output integrity books
```

Run these from the installed skill directory, or use the full path to the check script. Open and review the preview before applying, then close it and the source workbook. Use the actual code shown for that preview. The interactive prompt shows the source path and asks for `APPLY <code>`.

Before switching to live data, verify that the agent can read the workbook and the operating system prevents it from replacing or deleting the disposable ledger. Verify that an operator-confirmed correction creates a readable backup and receipt and that the last integrity check passes. See [interrupted replacement recovery](../SECURITY.md#separate-operator-workflow) before retrying a failed replacement.

For large workbooks, select a specific sheet for focused checks. Size the workspace for the largest sheet and for a full workbook copy during preview and apply. Review the [measured reader cases](benchmarks.md) when setting limits for your own fixtures.

## Known limit: a ledger that ends with a total row

Seen in 2.2.0 and 2.2.1, not fixed yet. When the ledger sheet ends with a total row (`Jumlah`, `Total`), `simulate` adds that row to the ledger totals, so they show twice the real amount. When the total is a formula, `preview` also stops with "the preview does not total what simulate proved" and keeps nothing. For now, simulate and preview on a copy of the ledger without the total row, and compare the ledger total that `simulate` prints with the one in the sheet.
