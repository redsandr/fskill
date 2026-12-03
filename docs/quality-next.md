# Quality direction after v1.2.0

Status: candidate work, 3 December 2026. This is a decision record, not a release claim.

## Product contract

Fskill should help a person make a finance decision with traceable evidence and a clear account of missing data. A result is useful only when the question, period, source population, approval state and finish condition are explicit. The current approval fingerprint covers task wording, owner, check, finish condition, target and the applicable Askboss decision lines. A decision with an explicit task mapping invalidates only those tasks; an unmapped decision applies to all. The agent must still update dependent task wording and reopen affected unfinished work. A completed task with evidence remains a historical result; new scope gets a new proposed task. Changes confined to an external variable file are not automatically detected until reflected in the plan. The next evaluation focuses on two paths: reconciliation and Askboss targets whose scope changes.

| Path | Success | Stop or qualify the conclusion |
|---|---|---|
| Reconciliation | Name the matching grain, expected population, source rows and exceptions; distinguish equality between two reports from correctness against underlying transactions. | Unreadable amounts, missing identities, an empty selection, or a source population that was never established. |
| Askboss | Show a reviewable task list, persist each edit, bind approval to the current task definition, and run only currently approved tasks. | A new task, changed period or task definition, missing document, ambiguous decision or an old approval that cannot be matched to current scope. Reopen unfinished affected tasks, then obtain fresh approval. |

## Architecture to test

Keep one small router, conditional domain instructions, a deterministic check engine, a durable plan and evidence store, and evaluator fixtures outside the shipped skill. Use the host's PDF and Word tools on demand; do not ship a new document reader. An independent reviewer is a candidate for material corrections, migrations and close decisions only. The reviewer should receive a small source packet and seek claims that exceed the evidence. This is a hypothesis until measured. The current plan is Markdown with a conservative parser for decision-to-task mappings. If field tests show frequent missed or unnecessary reopenings, move those mappings to a small structured state file and keep Markdown as the readable view; do not add more free-form parsing rules without that evidence.

## What to adapt from EGM

EGM separates skills, fresh-context reviewers, document standards and living design artifacts in its [architecture](https://github.com/google/elephant-goldfish-model/blob/main/docs/designs/architecture.md). Its [workflow guide](https://github.com/google/elephant-goldfish-model/blob/main/docs/getting_started.md) says to choose the skill for the present bottleneck and not force a full design cycle onto a small fix. For fskill, the useful translations are a short decision contract for large jobs, a reviewer with fresh context only for material conclusions, and periodic checks that skill instructions, engine commands, tests and documentation still agree. Keep financial source tracing and deterministic checks as fskill's own core. Do not copy a multi-agent swarm into every finance task; measure whether a selective reviewer improves decisions enough to justify its cost.

EGM's own [testing record](https://github.com/google/elephant-goldfish-model/blob/main/TESTING.md) separates offline checks, host runs and verification gaps. Fskill should report the same distinction for each claimed environment. Its public license and adoption do not establish financial accuracy or a 1000-fold performance gain.

## Evidence required for the next release

1. Baseline and candidate run blind on the same fictional cases, including partial approval, dropped and newly added tasks, changed scope, unreadable amounts, duplicate submissions and agreeing but incomplete reports.
2. Record rule violations, recall, false findings, tokens, wall time, tool calls and reviewer minutes per completed run. Report sample size and failures; do not call a single run a rate.
3. Verify host permissions for correction approval and the installed package on each host claimed as supported.
4. Run the generic and private-blocklist leak scans before publishing. Keep real case files out of the repository and change all names, identifiers and amounts in derived cases.
5. Sync installations only after the released source passes the gate. A candidate worktree is not an installed release.

## What remains unproved

The local code tests prove the check functions and fixture generator under their inputs. They do not prove that an agent follows the revised Askboss interview, uses the correct PDF/Word host tools, or reduces tokens. Those require live, repeated agent runs and human review. No 1000-fold performance or reliability claim is justified by the present data.
