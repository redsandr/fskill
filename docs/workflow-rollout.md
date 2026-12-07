# Workflow completion: acceptance and field gate

6 December 2026. This is the implementation record for the single-result route after v2.0.0. The candidate is in the GitHub source on `main`, but has no release tag and no claim of unattended production closing.

The user contract is simple: give the agent raw files and a goal; receive one workbook that can be reviewed, with source backups. The agent owns the intermediate investigation. The existing operator boundary still governs changes to an original ledger.

| Requested finish condition | Implemented evidence | Remaining field question |
|---|---|---|
| Give files and a goal | `workflow-start` accepts a folder and goal; packaged CLI test exercises it | Can an agent infer the intended population without extra questions on varied real folders? |
| Find relevant sources | Bounded sheet inventory, goal-specific domain hints and a full private source manifest; unsupported files are recorded for host reading, including PDF-only folders | Are its shortlist and the agent's choices correct across BPJS, MDR, assets, tax and bank cases? PDF transcription still needs independent source checking before numeric handoff. |
| Keep large work out of context | At most 12 sheets and six shortened headers per sheet print; exact matches print counts and five unresolved groups; private JSON stores detail | Measure actual model tokens, wall time and reviewer effort against v2.0.0 on paired runs |
| Settle easy cases | Unique exact key-and-amount matcher supports composite keys; duplicates and unreadable amounts stay open | Measure false matches with transaction-level ground truth |
| Explain hard cases briefly | The skill route asks for source-backed measured/inferred/open decisions; run status is compact | Test agent replies and COA decisions against independent accounting review |
| One main result | Handoff publishes one XLSX/XLSM and a backup folder; refuses silent overwrite | Check fidelity on a representative workbook with formulas, links and macros |
| Clean working files | Successful handoff removes only its owned private run folder; failures retain it; a matching partial publication can be resumed | Check interrupted runs and recovery on the target host |
| Preserve audit trail | Final workbook must contain source-backed audit decisions | Reviewers must confirm that each material inference and open item is actually listed |
| Verify figures before handoff | Every control row must balance and tie independently to selected rows in both the original source and result work sheet; source hashes and backup copies are checked | Confirm the chosen controls cover every required entity, account and period |

The local test suite checks the mechanics with generated CSV and Excel cases, including duplicate amounts, unreadable rows, a changed source, an incorrect control, a false source selection, a large sheet inventory, and a packaged CLI run. These tests do not certify an agent's judgement. The route adds about 3.1k instruction characters only when needed; the ordinary question route became shorter. Character counts are a context proxy, not billed tokens.

To promote this candidate, run paired agent trials on at least two structurally different example closing cases and one approved representative copy. Record the input population, independent expected result, false matches, missed rows, COA disagreements, money affected, review time, tool calls, tokens and final folder contents. Compare the result with an accountant's independent work. A zero grand-total difference alone is insufficient. If a material false match or unsupported workbook feature is found, keep the route at review-copy status and add a regression case before another release decision.

The month-long extension adds explicit source expectations, incremental versions and typed facts from different owners. Its local mechanics trial on generated files is recorded in [monthly-close-evaluation.md](monthly-close-evaluation.md). That trial covers two layouts and source-to-result controls; it does not replace the paired agent trial or accountant review above. A PDF or Word fact remains open until its source text is independently checked, and a balanced control does not decide account or period policy.

## 7 December 2026: grouped-payment hardening

`workflow-group-candidates` now sums declared journal detail groups and lists unique equal bank amounts for staff review. Ambiguous adjacent detail lines, duplicate bank amounts and wrong declared totals remain open. It never posts, zeros a detail or decides a COA. `workflow-finish` rejects changed values and formulas on copied source sheets with the same name, even when a replacement row makes the total agree. The guard accepts one exact source copy when two inputs share a generic sheet name. The local suite passed 238 tests (one skipped). In Sandbox 2, the previous review result was rejected for changed source cells; a source-faithful review workbook preserved all 67 original sheets. This is a fidelity and arithmetic gate, not a certification of transaction identity or accounting judgement. The accountant comparison and paired agent trial remain release gates.
