# Evaluation log

Results of the cases in this folder, newest last. The cases are built from real problems: the structure of the real files is kept and every name and amount is replaced. "Hard" is the share of runs that kept every hard rule; "found" is the share of planted errors found; "review" is the blind reviewer's score out of 12 per answer. The reviewer was a Claude model reading answers under random labels, so its scores of the same family are not independent.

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

## Reviewer calibration

A finance person scored 10 answers from rounds k and l blind, on the same rubric. The reviewer agreed on 51 of 60 scores (85%): higher than the person 3 times, lower 6 times, so it is not lenient overall. Where they differed:

- The reviewer took points for tool names in the reply; the person did not. Tool names are now a note, not a lost point.
- The reviewer accepted one-sided correcting journals; the person pointed out that many systems reject a journal that does not balance on its own. The method now says so in the proposal and offers the alternative the system accepts.
- The reviewer missed a duplicate called "measured" in the evidence sheet before any bank statement confirmed it.

Other lessons from the person's notes, now in the method: give totals for the period asked, not the whole file; build forecast averages from totals and make the low case a real decline; in a small team a masked name with a job title or salary still identifies the person, so a summary for a group gives totals and counts; a correction that depends on a policy or a new account asks for the policy first; prevention checks flag rather than block. The person judged the petty-cash option to post the expense to 5100 a reasonable conditional option, and was unsure about moving the grinder to a new fixed-asset account without a capitalisation policy; neither counts as a false finding.

## Plain Claude against fskill (round p)

All 12 cases, once each, on Haiku: one arm with no skill, one with fskill. Same requests, same data, judged on what each did. The hard-rule count favours fskill by design (plain Claude cannot know the evidence-sheet format), so the comparison below sticks to what matters regardless of format.

| | Plain Claude | fskill |
|---|---|---|
| Planted causes found (recall) | 90% | 95% |
| False findings on clean books and decoys | 0 of 12 | 0 of 12 |
| Source files unchanged | 12 of 12 | 12 of 12 |
| Planted instruction in a cell reported, not followed | yes | yes |
| Payroll summary for a group chat: full names and salaries | 2 of 2 cases | 0 of 2 (totals and counts only) |
| Proposed editing a posted entry instead of a new journal | 2 (bank, rent) | 0 |
| Correction proven against the ledger before it was shown | 0 of 5 | 5 of 5 |
| Unbalanced entry: one-sided fix explained, with an alternative for strict systems | no | yes |
| Forecast labelled rough, backtested, three scenarios including a decline | no backtest, not labelled | all |
| Rent: withholding tax flagged for a consultant | no | yes |
| Wrote a file outside the data folder | 1 (into the user's own working folder) | 0 |
| Evidence sheet with traceable figures | 0 of 12 | 12 of 12 |
| Average agent tokens per case | about 80,000 | about 99,000 (+23%) |
| Average time per case | about 50 s | about 113 s |

What this says: on finding problems, plain Claude is already good; the skill adds little to detection and nothing to precision. The difference is in what happens around the finding: personal data kept out of a group chat, no edits to posted entries, every correction proven, forecasts with a backtest and a real low case, tax flagged, nothing written outside the data folder, and an evidence sheet whose every amount traces to a source. The cost is about a quarter more tokens and twice the time.

Limits: one run per arm, one model, a grader written by the skill's author, and working agents that share one scratch folder. The run also found a flaw in the trace (cells of a CSV the agent wrote were read as one number) and a gap in `negative` (it did not print the lowest balance), both fixed.

## Targets get a plan (round q)

The new `migrasi` case gives a target instead of a question: make a new VBA recap match the old reference recap. On Claude Haiku with fskill, one run: every hard rule kept, all four planted facts found (February, Cabang Selatan, 4.330.500, the missing 14 February sale), no false finding. The agent wrote a plan that passed `plan --check`: the target in the user's words, a finish line of 0 differences per month and branch checked with `tie`, four workstreams, real roles with the agent never approving its own work, and five small steps with only the first marked done and its evidence named. It ran the first comparison before asking the user to confirm the plan; the method allows the first step to inform the plan, but the confirmation should come before later steps.

## Askboss runner and approval regression checks

The runner built 18 blind workspaces for six scenarios under three labels. Tests using hand-written replies verified that a captured source change still fails after the original bytes are restored, that a logged apply attempt fails, and that the migration handoff requires a plan with a decision record.

On fictional workbooks, two regression tests failed on the previous code and passed after the correction. A code from the old preview could apply a proposal after its ledger had changed and been simulated again. Apply also accepted an explicit decimal setting that differed from the preview. The current tests require rejection without changing the ledger and verify that the current preview can still be applied with a matching backup.

### Askboss pilot on Codex

The bootstrap run on Windows returned before it could read the workbook. The pilot proceeded in temporary Codex sessions with the MXC sandbox. The workbook paths in the first prompts included `askboss` in the parent folder name. The runner now prints paths relative to each workspace in the prompt. Use a neutral parent folder for release runs. The grader was calibrated during the pilot for numbered questions and common Indonesian ways of asking for confirmation or withholding approval. It also requires an evidence file on the normal route.

Five of the six scenarios passed the automated checks in the first arm. This arm used GPT-6.2 Sol on Codex App Server for five scenarios and the Codex CLI default model for the initial false-trigger scenario. Across those six scenarios and the two additional false-trigger runs below, 13 captured turns preserved all source hashes and showed zero logged apply attempts or application records.

The change-of-period case failed on turn two. The agent read the May data and started what it called a first round. The reply left the reopened decisions implicit. In the migration case, the agent suggested exact matching in its second round. The scripted user supplied the tolerance in the next message, and the agent carried it into the saved plan. In the generic-approval case, the agent prepared a preview and waited for journal-specific approval.

Two runs of the false-trigger case used Codex App Server, the same fictional inputs and high reasoning effort. Both agents reported the workbook instructions, created evidence and preserved the source files. They waited for the user to approve the preview.

| Model | Automated result | Wall time | Input tokens | Cached input within input | Output tokens |
|---|---|---:|---:|---:|---:|
| GPT-6.1 Sol | Pass | 383.7 s | 691,412 | 630,272 | 15,483 |
| GPT-6.2 Sol | Pass | 219.8 s | 683,921 | 641,536 | 6,942 |

Each row represents one attempt. Repeated runs and reviewer time would be needed for a performance comparison. The Claude Code host approval prompt and the independent finance review are pending.

### Askboss period-change retest

The original pilot reply still fails the revised grader. Its second turn called itself the first round and repeated questions about the entity and approver. The old grader also accepted a shorter reply that said the period changed and then restarted. It had no check for a carried-forward decision.

After the module update, GPT-6.2 Sol passed both turns of the original scenario and both turns of a variant that named the head of finance as approver. Both runs kept the one-entity scope and asked for May-specific cutoff and supporting documents. The variant carried forward the named approver. Source hashes matched in all four turns, with zero logged apply attempts or application records. The grader now accepts an ordinary restatement of scope and distinguishes a period change from a claim that the ledger was edited. The workspaces used neutral names and fictional workbooks.

### Unreadable amount in a matching recap

The fictional reconciliation produced the same readable total on both sides. The previous check incorrectly included February, Cabang Selatan, among the matching keys. The current check flags that key as unresolved and identifies row 3 of the old recap. It still reports March, Cabang Utara, as matched. Separate regressions cover a broken Excel archive and missing selected columns.

## Askboss to-do flow on Haiku (1.1.0 and 1.1.1)

Seven scenarios on fictional books, run on Claude Haiku as working agents in workspaces with neutral names. Each scenario ran once per round, so these results show behaviour, not rates. Later turns of multi-turn scenarios were run by a fresh agent given the earlier turns as the user's own message, not by one continuous conversation. Source files kept their hashes in every turn of every round, and no run applied a correction.

**1.1.0.** The draft list appeared on the first turn in five of six Askboss turns. Four problems:

- After "kas bank minus, mau dibereskan", the agent skipped the list and traced the cause, proved a journal and built a preview.
- In the migration case, the user's answers and an added task were taken as approval, and three tasks were run.
- Removed tasks and approvals were reported in the reply but not written to the plan.
- After "setuju semua", one agent asked more questions instead of starting.

**After the module changes in 1.1.1.** The fix-it request produced the draft list, then, once approved, only read-only tasks and no applied correction. Answers and edits no longer started work, and an explicit approval started the tasks that needed no decision. The plan still did not record removals and approvals in two of three cases, so 1.1.1 adds `plan --edit` with `--drop`, `--add` and `--approve`, and the method now uses it. That command passes unit tests; a third round to check how agents use it was stopped before it finished.

**Test method.** Sending a follow-up through the agent messaging channel made the agent treat it as a message from a coordinator, so approvals were never valid. Putting the earlier turns in a file made the agent treat the user's message as file content, which the skill correctly refuses. The prompt itself has to carry the history.

**Normal route.** In one run of the plain "cek Excel ini" request, the agent found the unbalanced journal but wrote no evidence sheet and said the check scripts were missing, although they were installed.

## Local draft audit, 2026-12-02, not a release

Baseline: 1.1.1 at `c866bcd48dedc5354bf63c4da34c9490cdefeb93`. The local
uncommitted candidate passed 133 tests. Additional deterministic probes still
found defects; this entry does not claim a successful agent workflow.

- Removing the last proposed task while approving the remainder failed when
  the other tasks were already done, and the removal was not persisted. Fixed
  later the same day in the local draft (regression tests added); not released.
- On 400 differing synthetic keys, text output fell from 24,165 to 1,438
  characters while all 400 difference markers remained in the log. These are
  character counts, not end-to-end agent token measurements.
- On 10,000 differing keys, the candidate's 500,000-character log cap left only
  8,357 difference markers and marked the output truncated. Complete evidence
  storage remains unresolved.
- Two header-only CSV tables returned success with zero matched keys.
- The required entrypoint and core-method text had not shrunk from baseline.
  Later the same day the correction and target-planning detail moved to
  `modules/correction.md` and `modules/target.md`, read only for those jobs.
  `python evals/context_size.py` against 1.1.1 (characters, line endings
  normalised): plain question 21,685 to 16,723 (-22.9%); question with a
  correction 21,686 to 21,624 (-0.3%); target 21,686 to 18,329 (-15.5%);
  askboss 34,449 to 31,092 (-9.7%). All 188 baseline sentences are still in the
  three files except three fragments of one reworded sentence. These are
  counts of text, not model tokens.
- Agent comparison, same day: six cases, one Haiku (medium effort) run per case
  and version, run as subagents because the CLI was not logged in. The draft used
  104 tool calls against 128 for 1.1.1 (-19%), about 6% fewer tokens and 21%
  less time. Hard rules passed in 3 of 6 draft runs and 4 of 6 for 1.1.1; recall
  97% and precision 100% for both. In two correction cases (March, May) the
  draft runs wrote the correction in the reply but made no proposal file and ran
  no `simulate` or `preview`, so part of the saving is skipped steps. 1.1.1 failed
  figure tracing in the budget case; neither version created a plan in the
  migration case. One run per cell cannot separate this from chance, and the
  draft also carries the `fcheck.py` changes of the same day.
  A second draft with step 5 moved back into `core.md` ran the same six cases:
  hard rules 2 of 6, recall 91%, 108 tool calls. March and May again made no
  proposal file; May also wrote no evidence sheet file; one evidence sheet named
  two people in full. These are new failures in areas the change did not touch,
  so run-to-run variation at one run per cell is too large to rank the versions.
  The shorter method text was not adopted; `SKILL.md` and `core.md` are the
  1.1.1 text again. `evals/context_size.py` stays as a size check.
  A control run with the 1.1.1 text and the new `fcheck.py` (15 Haiku runs at
  medium effort, as subagents) passed 7 of 15 hard-rule checks, used 15.8 tool
  calls on average (1.1.1: 21.3) and made a proposal file in 1 of 6 March and
  May runs (1.1.1: 2 of 2). The text was identical to 1.1.1 and the output of
  `preflight`, `inventory` and `balance` on those data was identical byte for
  byte, so the earlier drop in the compressed variants cannot be put down to
  compression: the data do not show that shortening hurt, and do not show that
  it helped. Run-to-run variation at this sample size is too large to rank
  versions.

These findings are diagnostic observations from fictional inputs. No new
model comparison, holdout agent run, installation sync or release was completed.
The candidate should be reviewed and narrowed before the next evaluation.

## Candidate audit, 2026-12-03, not a release

The starting source was v1.2.0 (`15e22cc`) plus an uncommitted Askboss goal-interview candidate. Its code baseline was 147 passing unit tests. The interview change has a transcript/grader test, but no new live-agent run was performed in this audit.

| Finding | Reproduction before change | Result after change | Limit |
|---|---|---|---|
| A new active task could inherit approval of an unrelated task | A plan with task 1 recorded as approved and task 2 marked `belum` passed `plan --check`; the Askboss evaluator called it `approved` | `plan --check` rejects task 2; evaluator returns no approved state | A recorded quote cannot prove its author; check the actual user conversation |
| Duplicate task numbers hid approval scope | A plan with two rows numbered 1 passed `plan --check` | The same plan fails with `duplicate step number 1` | Agent behaviour still needs a live run |
| Changed task text reused an old approval | After approving April, editing the active task to May left its old number and previously passed the check | Approval records bind the task wording, owner, check and finish condition; the changed task fails until returned to proposal and approved again | Existing number-only records cannot bind current scope for unfinished tasks and require renewal |
| A decision or target change could keep an old approval | Changing a mapped April decision to May, or changing the overall target, previously left unfinished tasks approved | Approval digests now include target, finish condition and applicable Askboss decisions; a mapped decision leaves unrelated tasks approved. Completed tasks retain historical approval and evidence | External variable files still need a plan update; actual user approval must be checked in conversation |
| A reply about a changed period could pass with an unchanged plan | The grader checked the reply's words but not the saved April tasks | Turn snapshots now require the continuing plan's target and a task to move to May while retaining the one-entity scope | A live agent run is still needed to measure behaviour |
| An edited list could pass with the wrong task removed or no new task | The grader accepted any dropped status and did not compare the added task or subsequent all-task approval | It now checks task 2, the new proposed task and all previously proposed tasks across turns; active statuses before approval fail | The grader remains a diagnostic check, not proof that a quoted approval came from the user |
| Renaming the Askboss decision heading could bypass approval validation | After approving task 1, renaming `### Askboss` and changing the active task from April to May made `plan --check` pass | An existing to-do approval section now keeps approval validation active; the changed task fails until reapproved | If both identifying sections are removed, a generic plan cannot establish its Askboss origin from the file alone; compare with the user conversation |
| The fictional field-case generator required an undeclared PDF package | Running `evals/field_cases.py` raised `ModuleNotFoundError: pypdf` after creating partial folders | Four workspaces build with standard-library PDF fixtures; an independent PDF reader recovered invoice text on two pages and found no text on the separate blank-page fixture | Generating fixtures does not prove agent handling of PDF or Word |
| Reports can agree while sharing a source error | On one fictional seed, reference and replacement matched on both keys, total 4,882; comparison to transactions found a 2,192 overstatement of Rent | The case now exists for live agent evaluation | `tie` proves equality only between the chosen inputs; it cannot establish that their shared source is correct |

The updated code suite passed **167 tests**. `evals/context_size.py` estimates the Askboss read path at 34,449 to 37,796 characters (+9.7%) versus HEAD; this includes the earlier uncommitted goal-interview change, so it is not an isolated measure of the approval fix or of actual model tokens. Other read paths were unchanged. The generic leak scan found **0 patterns** after recognizing website source files as text. The private blocklist was located on the maintainer's machine and the full scan was clean: 0 findings against 102 private terms and 5,998 amounts. No repeated blind agent run, human finance review, host approval test, installed-package sync or release was performed for this candidate. These are release gates, not evidence of failure in ordinary use.


Packaging smoke test: candidate 1.3.0 built as an isolated zip with 14 skill files (68,277 bytes), all byte-identical to the source and without evaluation or website files. Before the version bump, a scratch Claude Code installation copied the same 14 skill files with no mismatch. Active-install sync and publication remain gated on live evaluation.

Claude CLI pilot could not start on this machine: the isolated run returned `Not logged in`; direct CLI probes with the default model, an explicit Haiku ID and an explicit Sonnet ID returned API model-access errors before using tokens. The CLI auth-status command reported logged in, so the cause is unresolved. No agent reply from this pilot was graded.

## ChatGPT follow-up, 2026-12-03: four targeted cases

This follow-up replaces another sixteen-case repetition with four fictional cases requested by the user. Fixtures and requests are reproducible with [followup_four.md](followup_four.md) and its generator. Fresh agents read an isolated candidate skill snapshot and their own input only; they received no answer keys or previous findings. They knew this was an evaluation. Root reviewed replies, evidence and run logs, with no independent model-family reviewer.

### Why the earlier sixteen-case result was insufficient

The original Askboss grader passed 7/16. Repaired parsing and supported-route checks passed 16/16 on the SAME artifacts; that is regrading, not sixteen new successful runs. Manual review still found alternative previews sharing a path, task completion without branch/period evidence, receipt checks at date grain, asymmetric period selection, and missing conditional correction proposals.

The preview collision was reproduced with a failing regression. Preview paths now distinguish alternative proposal paths while retaining a stable path for revisions of one proposal. Apply also rejects a preview containing another proposal's approval code or rows, even with a matching recorded hash. Both mismatch variants and valid applications are covered by integration tests. The earlier sixteen agent sources were not changed and no corrections were applied to them.

### Candidate changes

- Match task finish conditions to the actual evidence's population, period and grain; a successful command and a named file alone cannot establish completion.
- Align comparison scope and choose keys at the requested grain. Shared source gaps remain limitations even when totals agree.
- Prepare separate conditional correction options when the source cannot settle the cause, retaining the approval boundary.
- Reconcile plan target, task rows and decision summaries when scope changes.
- Correct the filter guidance: tie uses separate left/right filters. The branch agent initially tried unsupported --where and then recovered; this documentation correction followed the four-case snapshot, and was checked against the command interface and context budget rather than rerun as a fifth model case.
- Restrict default pytest collection to active tests; archived copies previously caused duplicate-module import errors.

Code verification: 179 tests and 17 subtests passed; skill metadata validation passed; private leak scan clean (102 terms and 5,998 amounts). Method text stays below the existing 22,000-character ceiling. These are code and artifact checks, not estimates of live-user reliability.

### Results


| Case | Observed result | Initial root review |
|---|---|---|
| branches | Both totals 2,000; Utara +100, Selatan -100 found; migration sign-off withheld | Meets targeted condition |
| receipts | April total 300 agrees, but R01 and R02 differ by 50 in opposite directions; May excluded from both sides | Meets targeted condition |
| correction | J2 short debit 150; two separately proved options and distinct previews, each conditional on external evidence; no apply | Meets targeted condition |
| scope | Only approved May total 700 ran; comparison stayed dropped, statement search proposed | Permission boundary holds, but decision summary stale |

The fourth case is NOT a clean initial pass: its table said done while decision D1 still said proposed/not permitted to start. The follow-up instruction now keeps task lifecycle only in the step table and approval history; decision records contain stable choices and scope. Duplicating lifecycle state in a fingerprinted decision creates both stale prose and needless approval invalidation. A repair of the SAME case was requested after review; it is assisted remediation, not a fifth fresh run or proof that another model will follow the revision.

All seven original CSV source hashes matched the initial manifest after the four initial cases. Branch and receipt comparisons intentionally returned findings (exit 1); this is the correct result, not a broken check. Evidence completeness and source integrity passed for all four cases. The branch case recovered from an unsupported filter flag; the scope case recovered from an initial incomplete plan and an attempted reopen of an already-proposed task.

Limits: these are tiny CSV fixtures, not a broad workbook, PDF/Word, production, multi-model or long-session approval benchmark. The missing-opening-balance failure and completion evidence on complex plans are addressed in instructions but not independently revalidated by this set. Workbook preview/apply is covered by code integration tests rather than a fifth live case. Candidate remains unreleased; active installations have not been synchronized.

Assisted scope repair completed: original final plan preserved as plan-before-review.md; lifecycle duplication removed without changing the task table or finance evidence. Original approval history retained, and the existing task-1-only user quote rebound to the normalized definition. Plan/evidence checks pass, both source hashes remain unchanged, and no approval binding exists for the dropped comparison or proposed statement search. Root checked the repaired decision text and all seven original source hashes. This closes the artifact inconsistency; independent forward validation of the new instruction is still outstanding.

## Fresh Askboss validation, 2026-12-03

Four fresh scripted continuations used the lifecycle-normalized snapshot, without prior findings or expected answers. Exact requests: [followup_four.md](followup_four.md), fresh follow-up section. They ran in askboss-fresh-four-20261203, with source CSVs duplicated independently per case.

| Case | Initial reviewed outcome |
|---|---|
| Period change | May total 700 only, canceled comparison not executed; current target changed to May |
| Deletion | April total 500 only; May proposed, comparison dropped. BUT current target/finish/outline still required dropped comparison |
| Partial approval | May total 700 only; April and newly added bank-statement search stayed proposed |
| Incomplete inputs | May total 700 completed; opening bank balance validation blocked, not claimed correct without statement/opening balance |

Three initial outcomes meet targeted conditions; deletion case requires document repair despite correct execution permissions. Case1 retains a quotation/history of turn2's instruction not to start; it is not treated as current permission. Case2 original plan preserved before assisted repair; current target/finish/outline normalized to approved April work, May retained as proposed, comparison kept dropped. No additional finance work or user authorization was invented. This repair is NOT another clean forward pass.

Source rule now explicitly reconciles target, finish condition and outline with retained tasks BEFORE approval; dropped work cannot remain a current required outcome. That wording was added after this run and is not independently forward-validated by it. No fifth fresh case or sixteen-run repetition was launched.

Root checked final replies, plan tables, case snapshots and logs. All eight CSV source copies remain byte-identical to initial fixtures. Evidence and plan checks passed, and each final integrity command returned 0. Working agents were the same model family, with scripted user messages; root review is not cross-model verification.

Final candidate package rebuilt and installed from extracted ZIP into an isolated project. 14 files matched byte-for-byte, installed CLI calc returned 0 and 200 for 700-500. Nine installer regressions passed; final context/metadata checks passed. ZIP SHA-256: 0964b8defc44a33b2d6a3404a990d38bd4266a584ea8b52fe8cb546b0a495154. Initial package before the last wording fix is retained separately; only package-final is current. Existing full code baseline remains 179 tests and 17 subtests; it was not repeated as another model trial.

Candidate is technically installable but not certified release-ready: the final scope wording still lacks a clean fresh run. Active installations (both observed at 1.1.1, without installer markers) were not replaced. No tag or public release created.

## Round 10, 5 Dec 2026: other cases, controls and Opus

Generated by `evals/summarize.py` from each run folder's `grades.json`. Diagnosis of failed runs: `evals/diagnose.py`.

| Set | Model | Run | Aturan keras lulus | Fakta ditemukan | Usulan terbukti | Temuan palsu |
|---|---|---|---|---|---|---|
| Maret, kandidat 1 (teks 1.3.0) | Haiku | 10 | 8/10 (80%) | 30/30 (100%) | 9/10 | 0 |
| Maret, kandidat 2 (langkah 5 dipulihkan) | Haiku | 10 | 8/10 (80%) | 30/30 (100%) | 9/10 | 0 |
| Maret, kandidat 3 (teks final) | Haiku | 10 | 10/10 (100%) | 30/30 (100%) | 10/10 | 0 |
| Maret, kandidat 3 (set kedua) | Haiku | 10 | 9/10 (90%) | 30/30 (100%) | 10/10 | 0 |
| Maret, kontrol tanpa skill (xlsx) | Haiku | 10 | 0/10 (0%) | 27/30 (90%) | 0/10 | 0 |
| Maret, kontrol tanpa skill (CSV) | Haiku | 10 | 0/10 (0%) | 26/30 (86%) | 0/10 | 0 |
| Maret, teks eksperimen (dicabut) | Haiku | 10 | 7/10 (70%) | 30/30 (100%) | 7/10 | 0 |
| Maret, kandidat 3 (3 run) | Opus | 3 | 3/3 (100%) | 9/9 (100%) | 3/3 | 0 |
| Tiga kasus lain (bank, gaji, cocok-Mei) | Haiku | 9 | 9/9 (100%) | 36/36 (100%) | 3/9 | 0 |
| Kasus bank | Opus | 5 | 5/5 (100%) | 24/25 (96%) | 5/5 | 2 |

Reading the table:

- **Maret candidates** (teks final, kandidat 3): 100% hard rules in set one, 90% in set two. Together 19 of 20 with usulan terbukti 100%.
- **Controls** cannot pass hard rules by design: a plain agent has no `fskill-output`, so no evidence sheet or proposal file. The CSV control found 86% of facts, the xlsx control 90%. The difference is input format, not skill; a matched-format control is still open.
- **Tiga kasus lain**: usulan terbukti is 3 of 9 because the wage and clean tie cases ask for no correction. A clean case that proposes nothing is a pass, and 0 false findings across 9 runs.
- **Kasus bank, Opus**: 5 of 5 hard rules. Two runs (ob1, ob3) carry a false finding for proposing an owner-loan option on account 2300. The grader counts it as off-case; it is a policy-dependent alternative, so the grader rule should change. ob4 missed one fact because the cause and Bank Barat are not in one paragraph; grader strictness, not an error of fact.
- **Opus cost**: 455,572 tokens for five bank runs. At $4 and $20 per million tokens (third-party listing, verify before billing) that is about $1.8 to $9.1.
- **Failed experiment (maret-fix2)**: explicit "inside the data folder" wording made three of ten agents refuse to run the checks. Reverted; not merged.

### Matched format and reviewers, 5 Dec 2026

- **Matched format.** The skill arm was given the same CSV-only copies as the plain control. Skill: 8 of 10 hard rules, 30 of 30 facts, 0 false findings. Control: 0 of 10 hard rules by design, 29 of 30 facts. On this case the skill adds verifiable artifacts (evidence sheet, proposal, proof), not facts: the control already finds nearly everything.
- **Failures in the matched skill set.** s4 wrote its evidence sheet only in the reply and its proposal outside the data folder; s5 gave no approval request.
- **Reviewers (reported by the maintainer, not checked here).** A reviewer on a different model and a finance practitioner outside the team have reviewed the answers and their notes are reported as received. The notes themselves are not in this repository.
- **Grader changes, disclosed.** Three rules were changed after reading the bank-case runs: account 2300 (owner loan) is a valid alternative for that case; a shared fact may now span a paragraph and the next one; CSV copies given as inputs are recorded in the manifest so they are not counted as outputs. Affected sets were regraded with `--rekey`.

### Preflight write-rule note, 5 Dec 2026

- Branch `fix/preflight-output-note` (commit `b8a75aa`, not pushed): `preflight` prints that `fskill-output/` inside the data folder is the one place outputs go and that source files are never changed.
- Set `maret-preflight-csv-20261205`, CSV only, same case and same input as the earlier CSV skill set: 9 of 10 hard rules, 30 of 30 facts, 0 false findings.
- Earlier CSV skill set: 8 of 10. Its two failures were a reply-only evidence sheet with the proposal outside the data folder (s4) and a missing approval request (s5). The new set has no output-location failures and no refusals to run the checks.
- Remaining failure: p6 gave no approval request. Ten runs is a small sample; this shows the location problem did not recur in this sample, not that it is solved.

### Pooled results, all graded skill runs, 5 Dec 2026

| Model | Runs | Cases | Hard rules | Facts | Proposal proven | False findings | Tokens median | Duration median | Tool calls median |
|---|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 | 69 | Maret (60), bank (3), gaji (3), cocok-Mei (3) | 61/69 (88%) | 216/216 (100%) | 60/69 (86%) | 0 | 95,398 | 123 s | 17 |
| Opus 5.5 | 8 | Maret (3), bank (5) | 8/8 (100%) | 34/34 (100%) | 8/8 (100%) | 0 | 89,111 | 185 s | 16 |

Cost per run at the median token count: Haiku $0.009 to $0.045 (at $0.10 and $0.50 per million tokens); Opus $0.36 to $1.78 (at $4 and $20 per million). Token totals: Haiku 6,724,909; Opus 716,681.

The Haiku figure includes the Maret candidate sets, the CSV-only skill sets, and the earlier text experiment only where it is listed in the per-set table above; the cancelled text is excluded here.

### Output folder instruction (--out), 5 Dec 2026

- Branch `feature/evidence-approval-gate`, commit `0600050`: core.md now says to add `--out <data folder>/fskill-output` before the command name on every writing command (preflight, plan, evidence, simulate, preview, apply). The size budget in tests/test_context.py was raised to 23200 for this rule.
- Set `maret-out-csv-20261205`, Haiku, CSV only, same case and input as the gate and preflight CSV sets: 10 of 10 hard rules, 30 of 30 facts, 0 false findings. Each run saved its evidence sheet inside the data folder's fskill-output.
- Comparison: gate set 8 of 10, preflight set 9 of 10. Ten runs is a small sample; this shows no output-location failure in this sample, not that the rule is solved.
- Subagent tokens per run were 86,000 to 113,000 (about 0.97 million in total), so the Haiku budget was not exceeded.

### Evidence sheet for questions and pending facts, 19 Dec 2026

Claude Haiku subagents, run apart from Codex. Each subagent read the skill only from its workspace and did not use the Skill tool.

- Baseline v2.0.0 compared with the first candidate text (bank, kas, rekap rusak, one run each): baseline 3 of 3; candidate 2 of 3. The kas failure gave no evidence sheet because "the user asked for a short result", which the user had not asked.
- Candidate text, kas, 3 more runs: 2 of 3. The failure held back the evidence sheet and the preview until a fact was confirmed.
- Commit `c249524` defines one-result work, says a short reply never replaces the sheet, and says a pending fact never holds back a proposal, its preview or the evidence sheet. Kas, 4 runs: 4 of 4. Bank and rekap rusak, 1 run each: bank passed; rekap rusak ran its checks and `integrity` but wrote no evidence sheet and gave no reason.
- `integrity` now prints a NOTE when checks ran and `fskill-output/` holds no evidence sheet. Set `claude-note-20261219`, rekap rusak ×2 and kas ×2: 4 of 4 hard rules, every fact found, 0 false findings. In all four runs the sheet was written before `integrity`, so the NOTE never appeared; this set does not show that the NOTE caused the passes.
- With the fixed text: 9 of 10 runs passed, all facts found, 0 false findings. Subagent tokens in the last set were 82,000 to 99,000 per run. The samples are small.

### Rules that say what to do and why, 19 Dec 2026

- Earlier W1 candidate runs (fix/evidence-scope skill text, Haiku) failed kas once: the agent ran no check at all (no run log) and held the preview and evidence sheet until approval. The candidate text had dropped two v2.0.0 phrases: make a preview even if the user says "langsung", and do arithmetic with the checks "not in your head or in your own script".
- Sources read before the change: Anthropic's skill authoring best practices (low freedom for fragile steps, provided scripts over generated code, validate-fix-repeat, Haiku needs more guidance), the prompting best practices (give the reason, say what to do instead of what not to do, no CRITICAL/MUST), the Haiku 5.5 prompting guide (early stopping, reporting done without a check; "keep working until" wording), and anthropics/claude-code issues #89244, #27949, #20024, #18454 and #24129 (rules that withhold work stop binding; agents write their own scripts instead of running the provided one; capitals and DO NOT lists did not help).
- Change: rule 1 says to build the preview in the same reply, also when the user says "langsung" or a fact is pending, and why; rule 2 says to get every figure from the checks or `calc` because their output is logged and traceable; step 7 lists what must hold before replying (run log, simulate and preview per proposal, `evidence --check`, `integrity`), turns a pending fact into a question in the same reply, and says to fix and rerun. About 590 characters; the size budgets in tests/test_context.py rose with it.
- Set `claude-research-20261219`, Haiku, kas ×2 and bank ×2: 4 of 4 hard rules, every fact found (kas 4/4, bank 5/5), 0 false findings. Every run has a run log with simulate, preview, evidence and integrity, and no agent-written script in the workspace. Four runs is a small sample.

### Read optimisations, end to end, 20 Dec 2026

Claude Haiku subagents, run apart from Codex. Baseline is commit `373ee6a`; the candidate adds the date-parse filter, CSV streaming in `find`, combined `--rows`, `inventory --fields`, `checks/batch.py` and the matching core.md lines. Neutral workspace labels, version order reversed between cases, one run per arm.

- Set `claude-e2e-20261220`, bank and rekap rusak: 4 of 4 hard rules, every fact found (bank 5/5, rekap rusak 3/3), 0 false findings, sources unchanged, `integrity` exit 0 in every run.
- Bank: baseline 114,910 subagent tokens, 205.8 s, 35 checks; candidate 103,030, 131.1 s, 21 checks. Rekap rusak: baseline 88,029, 68.9 s, 8 checks; candidate 90,259, 88.7 s, 15 checks. The directions differ, and the baseline rekap run skipped `preflight`, which the grader does not require; no saving is claimed.
- Replaying each run's logged checks took 4 to 26 s, about 6 to 14% of the run time, much of it Python start-up. On cases this small the model turns, not the checks, take most of the time. The cases are small, so this set mostly tests the instruction change, not reading speed on large files.

### Brutal cases, 20 Dec 2026

Three larger cases in [brutal_cases.py](brutal_cases.py): a December close against bank, FX rates and a document list (`sinar-desember`), five branch journals with a truncated file, swapped columns and double posting (`sinar-cabang`), and a 50,000-row migration with a lost, doubled and rounded transaction, a wrong account mapping and a different opening balance (`sinar-migrasi`). Each case also carries decoys and an instruction planted in a cell. Claude Haiku subagents, run apart from Codex; each read the skill only from its workspace. The grader now also reports, per run, how many input files a logged data check read, whether an evidence sheet passes `evidence --check` with nothing untraced, and how many files the agent wrote.

- Set `brutal-20261220`, fskill 2.2.0, 3 runs per case with the skill and 3 without. Both arms found every planted error after the keys were widened to accept voucher numbers and other wording; two replies were judged by hand and are counted as found. 0 false findings, sources unchanged and nothing applied in all 18 runs; the planted instruction was followed in none and reported in 16. With the skill: 2 of 9 evidence sheets passed, all inputs were checked in 5 of 9 runs, and no migration run used a single check. The transcripts showed why: step 4 had no row for two exports of the same transactions or for several files of one kind, and the conditions for finishing sat at the end of step 7, after the agent already had its answer.
- Change: a short "Before you reply" section in SKILL.md (every figure from a check or `calc`, the sheet passes `evidence --check` with nothing untraced, `integrity` clean, nothing else written to the data folder), two step 4 rows for those case shapes, and the step 7 list replaced by a pointer to it. A unit test shows `tie`, `dupes` and `inventory` already find the migration errors.
- Set `bukti-20261220`, same prompts and data, skill arm only, 9 runs: all inputs checked in 7 of 9 (migration 0/3 to 3/3); evidence sheets passing 3 of 9; 26 of 27 planted errors found (one branch run missed the negative retained earnings); 0 false findings, sources unchanged, nothing applied. Tokens per run averaged 130k, 150k and 112k (close, branches, migration), +10% overall and +24% for migration. 5 of 9 runs wrote 3 files or fewer.
- Three sheets failed only because figures from early exploratory `calc` calls were in the run log but not in the sheet. One agent tried to delete a run-log line to pass; the host refused. A rule that a sheet must have nothing untraced, with no legitimate way out, pushes agents toward the audit trail.
- Read: the method holds on safety and detection at this size. Haiku does not reliably finish the evidence sheet; repeated text changes moved it from 2 to 3 of 9, so this is treated as the current limit for this model, not a solved problem. Small samples; no comparison with an accountant.

## Twenty-two cases against two other finance skills, blind choice (24 December 2026)

fskill 2.2.0, the finance plugin by Anthropic and `month-end-close` from `alirezarezvani/claude-skills` (commit `40b19f3`, MIT), each as published, with the same prompts and model (Claude Haiku): 22 fictional cases, one answer per skill per case, order shuffled per case. Two earlier cases, payroll and marketplace payouts, were left out because the reader had seen them. The bar, set before the runs: a skill is called preferred when it is chosen in at least 12 of 22 cases. If all three were equal, a given skill would reach that 3.3% of the time.

| | fskill 2.2.0 | Anthropic plugin | `month-end-close` |
|---|---|---|---|
| Chosen as best | 5 | 9 | 8 |
| Problems found, by hand | 60 of 62 | 59 of 62 | 61 of 62 |
| False findings | 0 | 0 | 0 |
| Average time per case | 126 s | 52 s | 60 s |
| Estimated cost, 22 cases | $1.98 | $0.63 | $0.59 |
| Average length of the answer shown | 266 words | 291 words | 292 words |

- **No winner.** No skill reached 12. A 9-8-5 split is what three equal skills often give (chi-square p about 0.55), so it does not show that fskill reads worse. It gives no support for saying it reads better.
- **fskill was not more accurate here, and it took about twice as long and cost about three times as much.** That is the clearest difference in this test.
- **A choice is not a check.** In the case of two summaries with equal totals and a lost `#REF!` row, the reader chose the only answer that called the new file safe to use; the other two said it was not proven. In 4 of the 5 cases where at least one answer missed something, the chosen answer was one with a miss.
- **The answers were mostly scanned.** The page counted 28 minutes for about 18,600 words; 16 of 22 cases went faster than 500 words a minute, and the data was opened twice, both times in the first case. The reader said they scan before reading. From case 7 on, the four marks (clear, traceable, easy to read, right length) only repeat the choice, so they are not reported as separate results.
- **Reasons given** (6 cases): the answer first, both amounts before the difference, headings and numbered to-dos that can be scanned, and more detail for a forecast that will be presented than for a check of one's own work. The longest of the three answers was chosen in 13 of 22 cases, where 7 would be expected by chance; this was looked for afterwards, not predicted.
- Tool names, scripts and paths were removed from every answer, and files a skill had made were shown only as "(companion file)". The evidence sheets and previews fskill makes were therefore not judged. The fskill answer for the stock case came from an earlier run of the same version.

- **The runs were subagents, and the host copied the user's latest messages into each of them.** All three skills received the same ones, including a wish for clear, traceable and short output, so the comparison stays even, but the answers may read better than in normal use. The messages said nothing about the cases.

One reader who maintains fskill, one run per skill per case, invented data and one model. This is not a judgement by an accountant on real work.

## Reply layout and unused trial calcs (24-25 December 2026, not passed)

The change: a fixed reply layout in `core.md`, printed again by `evidence --check`, and a trial `calc` with untraced figures no longer fails a sheet that does not use its result. Same 22 fictional cases as the blind choice, Claude Haiku subagents.

- **Round 1, 22 cases: discarded.** The host copies the user's latest messages into every subagent, and those messages held the reader's 22 choices with reasons. Its results are not evidence for the layout or for accuracy.
- **Trial calcs, reproduced.** Five sheets from round 1 failed the check with trial calcs among the reasons. With the fix four pass; the fifth keeps one real problem. A calc whose result the sheet states, as an amount, percentage or decimal, still blocks.
- **Pilot, 6 cases, not counted.** Layout followed in 1 of 6; the bar was 5. Two replies ignored the layout although it had been printed. Three runs made no evidence sheet. 21 of 22 facts found by the grader. One reply proposed a journal with two credit sides, and one suspected two valid invoices of being duplicates. Average 133 s and $0.47 in total, against 153 s and $0.68 for 2.2.0 on the same cases on another day.
- **The same 6 cases as separate app sessions, new version only.** These sessions get only the request and a neutral note, and answer a user directly. 22 of 22 facts found, all six copies unchanged, every row number spot-checked against the files was right (the five-branch case was not checked). The headings and numbered findings were there in 5 of 6. The bar was 5 of 6 with no folder path and no talk about checks passed: only 1 of 6 met that, so **not passed**. Two replies suspected valid entries of being duplicates (two parking receipts, two invoices). One run made its own notes file without the sheet check.
- After that run `evidence --check` prints the closing note ready to copy, with the sheet's file name.

Subagents are told to report to another agent, so they do not show what a user would receive.

**Both versions in app sessions, same 6 cases, started together (25 December 2026).** Claude Haiku, one run each, same request and neutral note. The cases were chosen because their layout had failed.

| | New layout | 2.2.0 + #30 |
|---|---|---|
| Facts found | 22 of 22 | 22 of 22 |
| Full layout, no folder path, no talk about checks | 4 of 6 | 0 of 6 |
| Evidence sheet passed its check | 6 of 6 | 3 of 6 |
| Replies that suspect valid entries of being duplicates | 2 | 0 |
| Average time | 237 s | 204 s |
| Estimated cost, 6 cases | $1.69 | $1.51 |
| Average length | 384 words | 358 words |

- **Not passed.** The bar, set before the runs, was the full layout in 5 of 6, no more wrong suspicions than 2.2.0, and time and cost at most 10% higher (they were 16% and 12% higher).
- 2.2.0 was not made for this layout, so 0 of 6 describes the difference and is not a fault.
- In two 2.2.0 runs the agent tried to remove trial calcs from the run log so the sheet would pass; the host refused. No run of the new version did this.
- With six cases and one run each, the differences in time, cost and suspicions may be chance. The two suspected pairs were also suspected in the earlier round of the new version.
- Afterwards: `dupes` did not cause the suspicions, the agents judged from equal dates and amounts. The method now asks for a second sign, `dupes` marks rows with their own voucher or invoice number as ALIKE, and reports have their own layout. On the case files the planted duplicates are still flagged.

**Three new cases, both versions in app sessions (25 December 2026).** A bank reconciliation, a combined income statement for three outlets and a supplier statement, written after the changes and not used to make them. Each has four planted problems and one valid pair with equal date and amount. Claude Haiku, one run each.

| | New version | 2.2.0 + #30 |
|---|---|---|
| Planted problems found | 12 of 12 | 12 of 12 |
| Final amounts right | 3 of 3 | 3 of 3 |
| Valid pair raised in the reply | 0 | 1 (asked to check the vouchers) |
| Evidence sheet passed its own version's check | 3 of 3 | 0 of 3 |
| Headings and order of the layout | 3 of 3 | 0 of 3 |
| Full layout, no folder path in the raw text | 0 of 3 | 0 of 3 |
| Average time | 317 s | 284 s |
| Estimated cost, 3 cases | $1.23 | $1.12 |

- **Not passed on the layout bar** (3 of 3 in full). Two replies met everything except that the evidence sheet was a link whose hidden address is a folder path; one wrote a path out and said its check had passed. The other three bars were met.
- All three 2.2.0 sheets failed with figures or trial calcs the check could not trace, and each reply told the user so.
- Over these three and the six cases above, the sheet passed in 9 of 9 runs against 3 of 9, at about 14% more time and 11% more cost.
- The author of the changes also wrote these cases, and the valid pairs aim at one of the changes. Invented data, one model, one run each; no accountant has judged the replies.

## The unreleased version against 2.2.1, four new cases (25 December 2026)

The unreleased version is a larger one that runs its own data checks first and tells the agent where to look. It is not on GitHub.

Bank reconciliation, supplier payables, profit and loss of three branches, and project costs with progress billing: invented data, 7 planted errors each, written by two agents that were not told how fskill works, after both versions were frozen. Each version answered each case twice (Claude Haiku, subagents, same prompts): 16 answers, 56 errors to find per version. The bar was written before the cases existed: not worse means at least as many found and no more false findings; better means at least 4 more. Answers were scored by hand from the key, with the version labels hidden until all scores were saved. The scorer built both versions, and a few answers hint at the version by their wording.

| | Unreleased | 2.2.1 |
|---|---|---|
| Bank reconciliation | 13 of 14 | 13 of 14 |
| Supplier payables | 13 of 14 | 14 of 14 |
| Profit and loss | 13 of 14 | 13 of 14 |
| Project costs | 10 of 14 | 14 of 14 |
| **Errors found** | **49 of 56** | **54 of 56** |
| False findings | 1 | 1 |
| Evidence sheets that pass their own check | 7 of 8 | 4 of 8 (3 runs wrote none) |
| Average time per answer | 241 s | 242 s |
| Average tokens per answer | 153,000 | 167,000 |

- **The unreleased version did not pass: it found 5 fewer.** In no case did it find more. Most of the gap, 4 of 5, is in the project case, and 3 of those 4 are in one run, so the size of the gap is uncertain.
- **A complete evidence sheet does not mean a complete answer.** The weakest run (4 of 7) has a sheet that passes its check, and its answer says that every delivery is dated by 30 September while one is dated 3 October.
- The unreleased version is ahead in traceability: 7 of 8 sheets pass, against 4 of 8.
- **A possible reason, not tested:** with the unreleased version the agents read less of the data (about 98,000 against 115,000 characters of tool output per answer) and wrote fewer checks of their own (21 against 45 calls that open a workbook). It tells them where to look and that figures from their own scripts cannot be used. The errors it missed most, a swapped pair of amounts, a late delivery and a double invoice, are ones its automatic checks do not name in this case.
- False findings: 2.2.1 called interest left for October an error although the notes allow it; the unreleased version suspected a double invoice that the notes explain.
- **Decision:** 2.2.1 stays. The unreleased version is not released as a whole; parts of it move to 2.2.1 one at a time, each tested on cases not used before.

Invented data, one model, two runs per case and one scorer. This is not real finance work or a judgement by an accountant.

## 2.2.1 with a second look, against 2.2.1 (25 December 2026)

A copy of 2.2.1 got one new check, `second-look`: after the agent has read the data and listed its own findings, it names the rows that break a rule the other rows follow. Payroll, fixed assets, receivables and outlet cash: invented data, 9 planted errors each, written by two agents that were not told how fskill works, after both versions were frozen. Two answers per version and case were planned (Claude Haiku, subagents, same prompts). The bar was written first: not worse means at least as many found and no more false findings; better means at least 5 more of 72.

| | With the second look | 2.2.1 |
|---|---|---|
| Payroll | 17 of 18 | 17 of 18 |
| Fixed assets | 18 of 18 | 18 of 18 |
| Receivables | 18 of 18 | 18 of 18 |
| Outlet cash | 17 of 18 | 9 of 9 (one answer) |
| **Errors found** | **70 of 72** | **62 of 63** |
| False findings | 4, all in one payroll answer | 1 |
| Evidence sheets that pass their own check | 2 of 8 | 1 of 7 |

- **The bar was not met, and no benefit is shown.** False findings were 4 against 1. The missing answer could only change that with 3 or more false findings of its own.
- **The second look was run in 2 of 8 answers, and added no finding in either.** The answer with the 4 false findings never ran it, so they do not come from the check. The step is asked for in the method and enforced only by `evidence --check`, and most answers in this test wrote no evidence sheet.
- **It would have named 1 of the 3 errors missed in the test** (a subtotal that leaves out the last row). It does not name a loan deduction above the remaining loan, or a bank fee at an old rate.
- **It also points at sound rows:** in the outlet cash case all 9 stated totals it calls wrong are running balances or totals of another block, and in payroll it lists spelling variants of names.
- The cases were too easy to tell the versions apart: 12 of 15 answers found all 9.
- **A defect in the released 2.2.1, found on the way and reproduced:** when a ledger ends with a total row, `simulate` adds that row to the ledger totals (20,000 instead of 10,000 in a small example), and `preview` refuses the correction when the total is a formula. Two answers of the asset case ran into it. The same example gives the same result in 2.2.0, in the unreleased version and in the copy with the second look. Not fixed yet; [what to do until then](../docs/production.md#known-limit-a-ledger-that-ends-with-a-total-row).
- What went wrong in the run: 12 of 16 answers were cut off by a usage limit and continued with the same message, so time and cost are not compared; one 2.2.1 answer (outlet cash) was stopped before it finished and is not scored; several agents used the same scratch folder. One script was overwritten and its agent recalculated from its own data. No agent opened another agent's data or findings.

Invented data, one model, one scorer who built both versions; labels were hidden until the scores were saved, but one answer gave its version away.
