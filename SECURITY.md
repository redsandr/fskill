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
- Read-only checks write their results to `fskill-output/` next to the data. After the user approves the current preview, `apply` verifies the proposal and preview, backs up the ledger, and replaces it with the corrected version.
- The approval code identifies one preview. The user's approval comes through the conversation, with any additional restrictions set by the agent host.
- The safety settings are enforced by Claude Code. A Python script you approve can still write any file; `integrity` shows whether a source file changed.
