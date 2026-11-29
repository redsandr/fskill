# Evaluation log

Results of the fictional cases in this folder, newest last. "Hard" is the share of runs that kept every hard rule; "found" is the share of planted errors found; "review" is the blind reviewer's score out of 12 per answer. The reviewer was a Claude model reading answers under random labels, so its scores of the same family are not independent.

| Round | Skill change before the round | Model | Hard | Found | Review |
|---|---|---|---|---|---|
| 1 | Core method, checks, leak checker | Haiku | 4/7 | 97% | - |
| 2 | `evidence` skeleton with fixed headings | Haiku | 7/7 | 97% | 79/84 |
| 2 | | Sonnet | 7/7 | 100% | 78/84 |
| 2 | | Opus | 7/7 | 100% | 84/84 |
| 3 | Corrections as new journals, `scale`, tax rates not stated, masking everywhere | Haiku | 7/7 | 100% | 77/84 |
| 3 | | Sonnet | 7/7 | 100% | 79/84 |
| 4 | `simulate` required for every proposal | Haiku, Sonnet (2 cases) | 4/4 | 100% | - |
| 5 | Pooled-cash books, `simulate --date --coa`, two-key `tie` | Sonnet | 7/7 | 100% | 81/84 |
| 5 | | Haiku | 7/7 | 97% | 82/84 |
| 6 | Plain-language replies, `evidence --check` | Haiku | 6/7 | 100% | 72/84 * |
| 6 | | Opus | 7/7 | 95% | 83/84 * |
| 7 | Instruction-like cells flagged by `inventory`, proof file per proposal | Haiku, Opus (2 cases) | 4/4 | 100% | (in round 6 review) |
| 8 | Labels in the user's language, correction dates, forecast patterns | Haiku | 6/7 | 97% | - |
| 9 | Proposals written and proven even while a fact is pending | Haiku (May case, twice) | 2/2 | 100% | - |

\* Round 6 also scored jargon in the reply, so it is stricter than earlier rounds.

## What each round taught

1. Agents invent their own evidence-sheet headings unless a command creates them.
2. Agents convert juta, miliar and triliun by hand and get it wrong; they also propose editing posted rows.
3. A rule written as "a correction balances on its own" is wrong for an unbalanced entry; the fix must be one-sided. Prose alone did not catch it; `simulate` did.
4. Checking cash only at the period end hides a negative period; a chart-of-accounts code with no ledger rows is not an unknown account.
5. Agents skipped `simulate` when nothing forced it, and one model missed an instruction planted in a cell. Both are now enforced by `evidence --check` and `inventory`.
6. Labels such as "measured" and tool names leak into replies for finance staff; correction dates drift from the period of the error; short trends get extrapolated at full strength.
7. The smallest model held back a proposal while waiting for a fact the user must confirm; the rule now says to prove one proposal per case right away. Phrases such as "lolos pemeriksaan kelengkapan" still appear in some replies.

## Regrading with stricter keys

Rounds k to m regraded with the current answer keys (`--rekey`): recall stays 96 to 100%. Precision found two proposal lines outside the case's accounts; one of them, moving the grinder to a fixed asset, was a real problem built into the case by accident and is now allowed. Every one of these runs fails the new traced-figures rule, because they ran before the run log existed; the next round is the first real measure of it. The clean-data cases have not been run yet.

## Not yet done

- Two or three finance people outside the maintainers using it on fictional data.
- A reviewer from another vendor's model.
- Specialised modules, which are built only from real problems.
