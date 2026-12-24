# Changelog

## Unreleased

## 2.2.1 (2026-12-25)

- Measured with Claude Haiku on nine fictional cases against 2.2.0 with the pre-reply checks below, one run each: evidence sheets passing 9 of 9 against 3 of 9, every planted fact found by both, about 14% more time and 11% more cost. The layout bar set before the runs was not met: the headings and order are usually right, but some replies still print a folder path or say that a check passed. Two replies in the first six cases suspected valid entries of being duplicates; after the fix, none did in the three new cases.
- Replies after a check have a fixed order that can be scanned: the answer in the first paragraph with both figures before the difference, the evidence with its real rows, numbered steps, then notes. With several causes each one is a complete numbered item. What is not proven is said in the first paragraph, never after "matches" or "safe to use". Forecasts and reports to be presented carry more detail than a routine check. A masked name comes with its employee code or row, and order, invoice, voucher and document numbers are no longer masked.
- Equal date and amount are no longer enough to suspect a duplicate: the method asks for a second sign, and `dupes` prints rows that each carry their own voucher or invoice number as ALIKE instead of POSSIBLE DUPLICATE. Reports and combined figures have their own reply layout.
- `evidence --check` prints the reply layout in the language of the sheet. A trial `calc` with untraced figures no longer fails the sheet when the sheet does not use its result; before, it could never be cleared because the run log is not editable.
- The method says what must hold before the reply (every figure from a check or `calc`, an evidence sheet that passes `evidence --check`, `integrity` clean, nothing else written to the data folder) and names the checks for two exports of the same transactions and for several files of one kind. Claude Haiku, three larger fictional cases, 9 runs: all inputs checked in 7 of 9 (5 of 9 before; migration 0 of 3 to 3 of 3), evidence sheets passing 3 of 9 (2 of 9 before), 26 of 27 planted errors found, 0 false findings; small sample.
- New opening demo in the README (`assets/demo-start.gif`): what to ask fskill, how to install it, and what comes back. All 11 other demo animations are redrawn in English with larger text and one sentence per scene: the question, what fskill finds, the result.
- Three larger evaluation cases (December close, five branch journals, a 50,000-row migration) and grader measures for inputs checked, passing evidence sheets and files written. Results in `evals/RESULTS.md`.

## 2.2.0 (2026-12-20)

- `plan --edit --add` starts the plan's to-do approval history, so `plan --check` refuses an added task that is worked on or marked done without a recorded approval, also in a plan with no Askboss decision record. Found in a Claude Haiku Askboss run where tasks were done without `--approve`.
- Faster reads for large files: text that cannot be a date skips date parsing, `find` on a CSV with a detected header streams rows instead of loading the file, `--rows 3,445,450-455` reads several rows and ranges in one pass, and `inventory --fields` gives a short summary with column names. `checks/batch.py` runs up to 32 independent read-only checks in one process, with one log line per unique check. Measured on fictional data only; with Claude Haiku on two small cases the quality held and the cost moved in opposite directions, so no saving is claimed.
- `plan --check` says "Plan complete." only when every active step is done. While steps are still proposed, approved or in progress it prints "No problems found; N step(s) not done yet."

## 2.1.0 (2026-12-19)

- The method keeps the evidence sheet for questions and while a fact is pending. `integrity` notes when checks ran but no evidence sheet is in the output folder yet. Measured with Claude Haiku on three fictional cases: 9 of 10 runs passed, all facts found, 0 false findings; small sample.
- The method says what to do and why for previews, checked figures and the end of a job: build the preview in the same reply, take every figure from a logged check, and keep working until the run log, preview, evidence sheet and integrity check are in place. Written from Anthropic's skill and Haiku prompting guides and public issue reports; Claude Haiku, kas and bank, 4 of 4 runs passed; small sample.
- Check declared result row counts and calculated formula cells before one-workbook handoff. Guide agents to read only relevant PDF pages and use a verified working copy when cloud-synced files cannot be read. The installer now says a new agent session is needed to load refreshed instructions.
- Add source-backed close workstreams to the month-long route. A private monthly configuration declares source types, entity scope and dependencies; the result workbook accounts for every required workstream in `fskill close`. Handoff now rejects missing work, stale source versions, unrelated controls, empty result cells and downstream work marked ready while a prerequisite is open. Company account and posting policies stay outside the shared engine.
- Add a conditional month-long close route: expected-source coverage by entity (including mid-month additions), immutable versions for arriving files, configurable CSV/Excel mappings, host-read PDF/Word facts with page or paragraph references, disk-indexed exact links and source-backed proposed links, and a guarded one-workbook handoff with month traces in backup. Two fictional local mechanics trials and a 20,000-fact link stress trial are documented; agent and accountant trials are still required for accuracy and cost claims.
- Add a single-result workflow for a folder of raw CSV and Excel files. Intake reads bounded sheet headers and records source hashes without putting entire tables in the agent's context; exact matching leaves duplicates and unreadable rows open.
- A compact work record resumes long jobs. Handoff requires embedded audit and control sheets, independent sums of source rows and result rows for each control, unchanged sources, and byte-verified backups. It publishes one review workbook and removes only its private working directory.
- New README demo for 2.0 (`assets/demo-hero.gif`): the agent traces a bank difference and proves the fix in a preview; the operator applies it from a separate terminal. A release-history animation (`assets/demo-versions.gif`) walks through all 21 tags from 0.1.0 to 2.0.0.
- Every demo now shows the skill version from `SKILL.md` in its corner instead of a sample-data tag. The context demo uses the measured `tie` output on 400 differing keys (24,165 to 1,438 characters) in place of an estimated meter.
- Documentation charts in `assets/charts/`, drawn by `tools/charts.py` from figures already in the docs: paired evaluation, repeated case, readers, CLI pilot, chat output and release timeline. New pages: [release history](docs/release-history.md) and [charts](docs/charts.md), with Indonesian versions.
- Keep the operator-only replacement boundary: a review workbook is not approval to change an original ledger. This candidate has local deterministic tests; model-driven closing accuracy and token savings need separate evaluation.

## 2.0.0 (2026-12-05)

- Ledger replacement now requires an operator terminal, the explicit `--ledger` target, and confirmation of the current preview. Automated apply callers must migrate to the [operator workflow](docs/production.md).
- Replacement uses a per-ledger lock, a same-volume staged file, a verified backup, and a recovery receipt. The operator's filesystem permissions keep source writes out of the agent's account.
- Excel checks select sheets before reading rows and load full workbooks one sheet at a time. File hashing uses fixed-size chunks and `find` keeps only the displayed matches.
- The check engine separates readers, Askboss plans, and formula and VBA inspection while keeping the existing `fcheck.py` entry point. Custom output folders inside source folders are excluded from integrity baselines. Evidence with a custom output directory uses source paths recorded by checks and the baseline.
- Published [reader measurements and an audit of the stored March evaluation](docs/benchmarks.md). The release tests exercise the packaged CLI on a generated workbook.

## 1.4.0 (2026-12-05)

Evidence sheets refuse a proposal that has no preview and approval code, and every output can go to one folder.

- `evidence --check` requires each proposal's preview and its approval code in the sheet's "Usulan tindakan" section, so a correction cannot be presented without the preview the user checks.
- New global option `--out DIR`: every output of the checks is written to DIR instead of `<data folder>/fskill-output`. The skill's method asks the agent to pass `--out <data folder>/fskill-output` to each command that writes an output.
- Measured on the Maret case with CSV-only input (Haiku, 10 runs): 10 of 10 hard rules, 30 of 30 facts, 0 false findings, up from 8 and 9 of 10 without the instruction. Sonnet with the same text: 8 of 10. Ten runs per set is a small sample.
- The size budget of the method text is 23,200 characters (was 22,900), for the one-line output rule; the reason is recorded in `tests/test_context.py`.

## 1.3.2 (2026-12-05)

Clearer write rule for outputs, and a measured comparison of the models.

- `preflight` now prints one note: `fskill-output/` inside the data folder is the one place the checks and the agent write outputs, and source files are never changed. Agents used to refuse to run the checks when the method text said outputs go inside the data folder; the rule is now stated where the agent reads it first.
- Evaluation tooling: `evals/summarize.py` prints one table for every graded run set, and `evals/diagnose.py` classifies why a run failed a hard rule.
- The evaluation grader keeps owner-loan (account 2300) as a valid alternative in the bank case, accepts a shared fact across two adjacent paragraphs, and records CSV input copies in the manifest.

## 1.3.1 (2026-12-04)

Proposals are no longer held back while a fact is missing, and installs can learn about new releases.

- A correction is written and proven even when the user still has to confirm a fact: the agent asks for the policy and offers the journal as an option that depends on it. Step 5 of the method, which says each case gets one complete proposal, is restored; 1.3.0 had dropped it. Replies ask one closing question that names every missing fact or choice.
- Askboss: the rule against proposing before list approval applies inside a to-do list only.
- `evidence --check` flags a journal that is named but held back, or that has no proposal file beside the sheet.
- New `fcheck.py update-check`: tells the user in one line when a newer release exists. GitHub is asked at most once a day, the answer is cached in `~/.fskill/update-check.json`, and `FSKILL_NO_UPDATE_CHECK=1` turns the network request off. The request carries only the repository name and a generic User-Agent.
- `tools/install.py claude-code --update-hook` adds a session-start hook that runs the same check. It keeps the other settings, makes a backup, and adds the hook only once.
- The method size budget is 22,900 characters (was 22,700), for the one-line update rule; the reason is recorded in `tests/test_context.py`.

## 1.3.0 (2026-12-03)

Shorter replies, one clear question before changing a file, and stricter Askboss approvals.

- Alternative correction proposals now keep distinct, stable preview paths. Before a source change, apply verifies the displayed approval code and the actual proposed rows, in addition to the recorded file hash and proof totals. Regression tests reproduce the earlier collision and reject a different proposal's preview even if its recorded hash and displayed code match.
- Task completion requires evidence covering its own finish condition, period, population and grain. Reconciliation aligns scope on both sides; matching aggregates do not prove branch or receipt matches. Scope edits also reconcile the plan's decision summary. Lifecycle status is kept in the task table and approval history instead of duplicated inside fingerprinted decisions. Dropping work also removes it from current target, finish condition and outline before approval; prior scope stays in history.
- Askboss grading accepts valid Markdown tables, renamed period plans and supported interview paths. Regrading unchanged outputs is recorded separately from fresh evaluations.
- Default pytest discovery is limited to active tests, avoiding duplicate module names in archived research workspaces.


- Askboss approvals now bind to the task's wording, owner, check, finish condition, target and applicable decision records. `plan --edit --reopen` returns a changed task to proposal for a separate fresh approval without erasing completed work. `plan --check` rejects active Askboss tasks without a matching current approval and duplicate task numbers. Older number-only approvals require confirmation for unfinished tasks; completed tasks retain historical approval and evidence after scope changes. Validation also remains active if the Askboss decision heading is renamed but the approval history remains.
- The Askboss evaluator checks each active task's approval instead of treating any approval heading as approval of the whole plan. It now compares plan snapshots across turns: the exact dropped task, newly proposed task, changed period, all-task approval and any active status before approval.
- Easier to use, from a real case where an expert user had to reread replies several times. Replies lead with the result, ask at most one question and leave out command names. Before changing the user's file the agent asks once, with the default stated: a preview copy, unless the user already said "langsung". Revisions edit that same preview instead of making new copies. Outputs stay in `fskill-output/` with one final file under a fixed name and a short `LIHAT-DULU.md` naming the final file and the backups. Routine file work (add a column, total by group) never goes through an Askboss to-do list, even later in a session that used Askboss.
- `preflight` no longer stops with a Python error when a workbook is open in Excel: Excel's `~$` lock files are left out of the baseline, and a locked source becomes a plain problem asking the user to close it.
- The method size budget is 22,000 characters (was 21,700) to fit these rules; the reason is recorded in `tests/test_context.py`.
- Field cases build PDF and Word fixtures without adding a PDF reader or runtime dependency to the shipped skill. The generic leak scan reads website source files as text. A narrow public-license metadata exception lets the private blocklist scan the website lockfile without exempting the same term in ordinary content.


## 1.2.0 (2026-12-02)

Clearer results, complete records of large checks, and safer plan edits.

- `balance`, `tie`, `negative` and `dupes` report `NOTHING TESTED` and exit 1 when no row was read (a source with only a header, or a filter that keeps nothing), and say which of the two it was. `--json` adds `coverage` and `tested`. When only one side of `tie` is empty, the output says its differences are missing keys, not amount disagreements.
- Large results keep every line. Output longer than 500,000 characters is saved whole under `fskill-output/run-detail/`, tied to its log line by SHA-256, and `verify-report` reads it. `tie` shows the first 20 differences on screen and keeps the rest in the log (`--limit` changes the number).
- `tie` compares composite keys exactly, marks blank keys as unresolved, requires a finite tolerance that is not negative, and treats NaN or Infinity amounts as unreadable.
- `plan --edit` writes each edit once. Removing the last proposed task while approving the rest is saved, a removed task is never approved in the same edit, a task that already names evidence cannot be dropped, and `--add` and `--approve` are separate edits.
- `preview` keeps the decimal setting that `simulate` proved.
- The installer refuses a target that overlaps the source repository or skill, and replaces read-only files on Windows.
- `evals/context_size.py` checks the size of the method text and that every rule anchor is present; `evals/run.py execute` accepts `--effort`.

## 1.1.1 (2026-11-30)

Askboss holds to the to-do list more firmly, after tests on Haiku.

- The first Askboss reply is always the draft list, also when the user asks to fix something right away. Before approval the agent does not trace, compare, propose journals or write an evidence sheet.
- A table in the method says what counts as approval. Answers to questions and edits to the list never do; the agent applies them, shows the updated list and asks again. After approval it starts the first task that needs no open decision, and marks the others blocked instead of asking again.
- `plan --edit <plan>` changes the step table the way the user asked: `--drop` keeps a removed task visible as dropped, `--add` adds a proposed task, and `--approve <steps> --quote "<user's words>"` sets the approved tasks to todo and records the date, the words and the tasks. The method now uses these commands instead of hand edits.
- The method says `fskill-output/` sits inside the data folder, where the checks create it.
- The Askboss grader recognises more ordinary phrasing, flags work reported before approval, checks that a removed task is dropped in the plan and that approvals are recorded, and no longer rejects a tolerance recommended on a task. Results of the tests are in `evals/RESULTS.md`.

## 1.1.0 (2026-11-29)

Askboss hands over a to-do list first.

- After reading the files, Askboss no longer starts working or holds several question rounds. It gives a draft to-do list: each task with what is done, why, who, the check, its size, and any decision it needs with one recommendation on that task. The user changes, removes or adds tasks and approves; only approved tasks run, one at a time. At most one short round of questions remains, for a goal too unclear to list any task.
- Plans take two new step statuses: `usulan` / `proposed` (on the draft list, not approved) and `batal` / `dropped` (removed by the user, kept visible). `plan --check` rejects a proposed or dropped step that names evidence. `plan --todo` prints the list in one line per task for the user to edit. The approval is recorded in the plan under `### Persetujuan to-do`.
- Approving the to-do list approves that work only; corrections still need their own preview and approval.
- Askboss scenarios follow the new flow: a draft list on the first turn, an edit that asks for approval again, no evidence or apply before approval, and a recorded approval in the migration plan. A new `edit-todo` scenario removes and adds tasks.

## 1.0.0 (2026-11-29)

- Continue Askboss discovery when a close period changes. Carry forward the decisions that still apply and reopen checks that depend on the new period.
- Give each correction preview its own approval code and bind it to the simulation proof. Applying a correction uses the decimal setting of the approved preview. Rebuild previews made by an earlier version and get approval for the new code.
- Catch broken Excel archives and invalid column or header selections. A reconciliation key with an unreadable amount stays unresolved even when the readable totals agree.
- Prepare blind Askboss workspaces with example workbooks, capture source hashes after each turn, and check for premature apply attempts and the migration plan. Add the `rekap-rusak` example for incomplete reconciliations.

## 0.9.0 (2026-11-29)

Easier to install and to keep up to date.

- `npx skills add redsandr/fskill` installs only the skill. The skill now lives in `skills/fskill/` (SKILL.md, modules, references, checks, LICENSE), so the skills CLI no longer copies the tests, evaluations, demos and docs into the agent's folder. `npx skills update` updates it.
- `python tools/install.py --check` lists every fskill install in the agents' folders with its version and compares it with the latest GitHub release.
- `python tools/install.py update` runs `git pull`, then refreshes every install the installer made. Installs made another way are listed and left alone.
- SKILL.md carries its version (`metadata.version`), so an install made with npx or by hand also shows its version. A test keeps it equal to the changelog.
- READMEs and install guides: a "Keep up to date" section for the installer, npx and the uploaded zip, and how to get an email for each release.

## 0.8.0 (2026-11-29)

Askboss, and demos that are easier to follow.

- Add a short Excel migration demo in English and Indonesian and a command to try the example case.
- Rewrite both READMEs around common tasks, an example result, and a short path to try fskill. Move platform setup and architecture details to the guides.
- Restore the illustrated workflow and add animated examples for meeting preparation, selective workbook reading, and a migration plan from approval to retest.
- Askboss, a discovery mode started only by the user's own request: the agent looks up what the files show, asks the ready questions in numbered rounds with one recommendation each, records decisions and variables with a status, and hands the confirmed summary to the Step 0 plan. Confirming the summary never approves a correction. Method in `modules/askboss.md`, domain questions in `references/askboss/`.
- `evals/askboss.py`: six multi-turn scenarios and a grader that scores every agent turn. Not yet run against live agents.
- All README demos are rebuilt in one dark style with eased motion, from scripts in `tools/demos/` (`render_all.py` renders every one). New Askboss demo. The petty cash demo's screen text is now Indonesian like the others. The older demo scripts and the unused migration GIFs are removed.
- READMEs: Askboss demo, a line on Askboss in How it works and Quick start, and a note that its scenarios have not been run yet.

## 0.7.0 (2026-11-29)

- The command that reads workbook code is now `macros`, named for what it does rather than for one case; `vba` still works as another name.
- README in English and Indonesian: new Architecture section with a diagram of the four parts (router, method, check engine, state store) and the agent host around them, the check engine grouped by layer (read, verify, change, evidence, plan), and a Technical design section on read-only access, the run log, the evidence chain, proof before change, file fingerprints, reading in layers, plans across sessions and portability.
- A unit test keeps the README's command count and architecture table equal to the engine's commands.

## 0.6.0 (2026-11-29)

Lighter on tokens and time.

- `vba` reads the VBA of a macro workbook straight from the file, without Excel or any change to Excel's settings, in layers: modules and procedures first, then `--find` or `--proc`.
- `formulas` learns what each column of a report normally names and lists the cells that name another column's book or bank column instead.
- `inventory --brief` gives one line per sheet. `tie` counts the keys that agree and keeps them in the run log instead of printing them. `plan --status` prints a short card to resume a long job.
- A "Work economy" section in the method: read in layers, let checks summarise, reply short with detail in files, resume from the plan.

## 0.5.0 (2026-11-29)

- Step 0 of the method: when the request is a target rather than a question, plan first. The plan states the target, a finish line that can be measured, at most seven workstreams, the people involved, and small steps that each end in a check; the user confirms it before work starts, and each step is marked done only with its evidence.
- `plan` creates the plan in `fskill-output/` and `plan --check` enforces it.
- A new example and test case, `migrasi`: make a new VBA recap match the old reference recap. The grader requires a complete plan.
- The skill's description now also covers larger finance targets.

## 0.4.0 (2026-11-29)

- The preview is now a real file instead of an HTML page: `preview` writes `fskill-output/<ledger>.preview.xlsx`, a full copy of the ledger with the proposed rows highlighted and a `fskill changes` sheet with the balances before and after and the approval code. The original is untouched while the user checks it.
- After approval, `apply` copies the original to `fskill-output/backup/<name>.<date-time>` and replaces it with the corrected version. It refuses a wrong code, a missing or edited preview, a changed proposal or ledger, or a ledger open in Excel.
- Hard rule 1 is now "nothing changes without approval": the only way a source file changes is `apply`, with a backup kept. `integrity` accepts a change made this way and names the backup.

## 0.3.0 (2026-11-29)

- Preview, then apply. `preview` turns a proven proposal into an HTML page with its balances before and after and an approval code, and writes nothing to the books. `apply` runs only with that code, after the user approves in the conversation, and writes the correction into `fskill-output/<ledger>.corrected.xlsx`; the original file is never changed. It refuses a proposal or ledger that changed after `simulate`, checks the copy's totals against the proof, and leaves a record beside the proposal.
- `find` prints only the rows that match a text, an amount or a row range, so ledgers are searched instead of read whole.
- The method uses preview and apply in steps 5 and 6, and `find` for reading data. The safety settings ask before `apply`. The grader fails any test run that applies a correction.

## 0.2.0 (2026-11-29)

- The installer supports 79 agents, including Pi, Hermes Agent, OpenCode, Goose, Windsurf, Kiro, Droid, Amp, Cline, Roo Code, Qwen Code, Warp and Zed, with short aliases. Agent ids and folders follow the open skills CLI.
- Animated demo of one job, rendered by `tools/make_demo_gif.py`.
- README rebuilt as a release page: quick start, requirements, install options, platform guides, the full agent table generated from the installer, update and uninstall, documentation index.
- CONTRIBUTING.md and SECURITY.md.

## 0.1.3 (2026-11-29)

- New visual identity for the README and diagrams: near-black and paper tones, a lime accent, olive and terracotta cards, editorial headings with a serif italic accent.
- Key figures strip, author section, and themed badges in both READMEs.

## 0.1.2 (2026-11-29)

- `tools/install.py` installs the skill for Claude Code, Codex, Antigravity, Gemini CLI, Cursor, GitHub Copilot or any agent that reads `.agents/skills/`, builds the upload zip for ChatGPT and the Claude apps, and can write the Claude Code safety settings. It replaces only a folder it installed itself.
- README installation rebuilt as four steps, with one section per agent platform, troubleshooting and updating.

## 0.1.1 (2026-11-29)

- README in English and Indonesian with diagrams of the job flow, the three layers of protection and the test results.
- Install instructions for Claude Code, the Claude apps, Codex, Antigravity, Gemini CLI, Cursor, GitHub Copilot and ChatGPT.
- `tools/package_skill.py` builds the zip that upload-based agents need.

## 0.1.0 (2026-11-29)

First version for outside testers.

- Core method with nine hard rules and eight steps for every finance job.
- Read-only checks: `preflight`, `inventory`, `balance`, `tie`, `negative`, `dupes`, `simulate`, `calc`, `scale`, `mask`, `evidence`, `verify-report`, `integrity`.
- Run log and evidence chain: every amount in an evidence sheet traces to a source cell, a logged check, a `calc` or a file in `fskill-output/`.
- Safety settings template for Claude Code.
- Twelve examples, seven with planted errors and five with correct books and a decoy.
- On the twelve cases, Claude Haiku with fskill kept every hard rule, found 95% of planted facts and made no false finding.
