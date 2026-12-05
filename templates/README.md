# Safer setup for Claude Code

fskill's rules say the agent changes nothing without approval, keeps a backup of anything it replaces, and never posts to an accounting system. Those rules are instructions. [claude-settings.json](claude-settings.json) adds limits that Claude Code itself enforces, so a mistake is blocked instead of only discouraged.

## Use it

Copy the file to `.claude/settings.json` in the folder where you start Claude Code for finance work (merge it by hand if that file already exists). If fskill is installed somewhere other than `.claude/skills/fskill/` in that folder, change the two `fcheck.py` paths to where it is.

## What it does

| Rule | Effect |
|---|---|
| Allow reading, and running `fcheck.py` | The checks run without a prompt each time |
| Allow writing only inside `fskill-output/` | Evidence sheets and proposals are saved without a prompt |
| Ask before any other Python script | You see every script the agent writes before it runs |
| Deny `fcheck.py apply` | The operator runs the replacement from a separate terminal |
| Deny editing or writing Excel files | Ledgers and workbooks cannot be changed by the editing tools |
| Deny web access, deleting and `git push` | Data cannot be sent out or removed by those commands |

## What it does not do

- A Python script you approve can still write any file. Read it before you allow it. `fcheck.py integrity <data folder>` at the end shows whether any source file changed.
- CSV source files are not on the deny list, because proposals are CSV files in `fskill-output/`. They are protected by the method and by `integrity`.
- Use a filesystem sandbox or separate operating system accounts to enforce read-only ledger access for the agent. See [the operator setup](../SECURITY.md#separate-operator-workflow).

The exact rule syntax follows Claude Code's permission settings; check it against the version you run, and test once by asking the agent to edit a copy of an Excel file: the request should be refused.
