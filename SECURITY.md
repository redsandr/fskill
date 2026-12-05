# Security

## Supported versions

Only the latest release receives fixes. Update with `git pull` and run the installer again.

## Reporting a vulnerability

Please report privately through GitHub's **Report a vulnerability** form on the repository's Security tab. Do not open a public issue, and do not include real company data in the report; reproduce the problem with the example books in `examples/` instead.

Include what an agent could be led to do, the steps or the fictional file that triggers it, and the agent and model used. You will get an acknowledgement within seven days.

## What counts

- A way to make the agent change a source file, post a correction without approval, or follow an instruction hidden in the data.
- A way for a check to pass when its rule was broken, for example an evidence sheet with an untraced amount passing `evidence --check`.
- A way for real data to reach the repository past the leak checker.
- A gap in the safety settings template that lets an agent edit Excel files, reach the web, or write outside `fskill-output/`.

## Design limits

- fskill runs inside an AI agent. Your data is sent to the AI provider that agent uses, under that provider's terms.
- Checks write results to `fskill-output/` or the folder selected by `--out`. The preview code identifies the proposed change. The operator selects the ledger and confirms the reviewed preview in an interactive terminal.
- Separate operating system accounts or a filesystem sandbox enforce who can replace a ledger. The optional [Claude Code settings](templates/README.md) deny the direct apply command as an additional layer.

## Separate operator workflow

1. Give the agent read access to source ledgers and write access to its own output folder. Deny it writes, deletes, and renames in the source directories, including via inherited parent permissions. Give the operator write access to the source and a private working directory. Keep the operator's trusted fskill installation, working directory, backups, and receipts outside the agent's write scope.
2. Copy the proposal CSV into the operator's private directory. Choose the target ledger, sheet, and accounting columns yourself. Record a baseline with `integrity` and run `simulate` and `preview` again, all with `--out` set to the private directory. The resulting preview and proof are produced under the operator account.
3. Review and close that preview. Close the source in Excel as well. In the same operator-owned terminal and with the same `--out`, run `apply --ledger <source> --proposal <private proposal> --approve <preview code>`. Check the paths shown in the prompt and type the requested confirmation. The command keeps the original in the private output directory's `backup/`.
4. Rerun `integrity` with the same private output folder. Its baseline and apply receipt stay together there. Share the result with the agent for reporting.

An interrupted apply can leave a ledger lock or a `.applied.pending` receipt. The pending receipt records the expected original, replacement and backup. Check that no operator is still running apply before clearing a lock. If the ledger and backup match the recorded replacement and original hashes respectively, finalize the receipt by renaming it to `.applied.json` and rerun `integrity`. If the ledger still matches the original hash, archive the pending receipt before regenerating the preview and retrying. Investigate any other hash combination before proceeding.
