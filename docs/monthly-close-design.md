# Monthly close from scattered sources

Status: design for the approved Askboss work, 6 December 2026. The current released package is v2.0.0; the single-result route on `main` is still a candidate. This document describes a reusable method, not one company's posting policy.

## The work FSkill must connect

A close is fed throughout the month, then reviewed in the closing window. A staff interview named these source families and handoffs. The names below describe work types; they are not built-in account codes or required file names.

| Source family | Usual owner or origin | What it must connect to | What stays open without a decision |
|---|---|---|---|
| Bank movement | Bank export and the accounting journal | Transaction, entity, account, date and period | Combined amounts, deposits in transit, missing posting |
| Payroll and benefits | People team; benefit documents may be PDF | Employee register, role effective date, payroll, proposed journal | Role or cost classification that the sources do not prove |
| Discounts and merchant fees | Analyst export, settlement or reconciliation team | Merchant, bank movement, entity, branch and report | Gross/net basis, branch allocation, missing settlement |
| Payment processor | Processor export and branch reconciliation | Entity total, branch detail, cash receipt and journal | Detail that does not reconcile to the entity total |
| Assets | Purchase/spending register and asset schedule | Asset identity, acquisition date, useful-life policy and monthly adjustment | Duplicate recognition, policy or date that is unconfirmed |
| Rent | Contract in PDF or Word and a rent schedule | Contract, covered months, entity and monthly adjustment | Unreadable contract clause or changed term |
| Inventory and supplies | Prior-month spending and item register | Item, acquisition period and subsequent expense period | Unwritten or changed recognition policy |
| Tax, card, advance and distribution | Specialist export, PDF statement or other owner | Verified amount, account, entity, period and evidence | Tax treatment, account choice or authority not shown by the source |

The interview does not establish all daily work, source arrival times, posting policies or reviewer decisions. These are open discovery facts. A daily activity log should record received time, owner, source version, work performed, time spent, exception and handoff; do not infer those facts from the monthly interview.

## One month, many document types

The common structure is an **envelope**, not a universal transaction table. Every source has an identity, owner, entity, period, type, received time, immutable hash, version, and status. Its domain records keep their own fields: an employee benefit row, a lease term and a bank movement do not have to share columns. Every extracted fact also names an exact source locator: file and row, page, or paragraph. A source-to-source relationship names the business key and evidence used; similar amounts alone never establish identity.

An expected-source register records which inputs are required for a particular month and who owns them. It can be revised as the process changes, without hard-coding a bank, company, benefit type or worksheet name into the engine. A new file adds one immutable version and changes only the work that depends on it. A changed or missing source cannot silently retain a passing status.

A close-workstream register now records the activities that must appear in the result, their source types, entity scope and dependencies. The final workbook has one `fskill close` row per required activity and entity. The handoff checks active source-version IDs, relevant numeric controls, a nonempty result cell or an explicitly open decision, and the dependency order. This closes the gap where all source files could be present while one adjustment was silently omitted. The register is a process contract, not a company-specific COA or recognition policy; those stay in a private profile.

CSV and Excel can be read directly through bounded, configured mappings. PDF and Word are read through a host reader on demand. The host supplies extracted records with a page or paragraph locator; FSkill verifies their structure and linkage to the original file but cannot independently prove an OCR transcription from that metadata alone. Unverified extraction is an open item for review, never an automatic posting fact.

## Golden path and controls

1. **During the month:** register expected inputs, accept each file once, preserve its original version and inspect only its bounded sample. Record arrival and missing owners.
2. **Normalize and connect:** map source-specific columns to typed facts; join across sources only with a stated business identity at the correct grain. Keep ambiguous or incomplete relationships in a compact exception queue.
3. **Prepare accounting work:** use deterministic sums, schedules and reconciliation where the rule is known. The agent reasons about the small exception packet, marks measured versus inferred conclusions and leaves policy or COA decisions to the responsible person.
4. **Before handoff:** verify required sources, versions, row coverage, totals by entity/branch/period, unresolved material cases, and workbook fidelity. A balanced total does not prove that transactions were matched correctly.
5. **Hand over:** one review workbook with source register, audit, controls, proposed adjustments and open decisions, plus an original-source backup folder. Replacing a posted ledger remains an operator action.

These stages have different statuses: **input incomplete**, **ready for review with open decisions**, and **reviewed for operator action**. FSkill must not call a month closed just because the total difference is zero.

## Quality and cost are one gate

Reuse a source's hash and extraction result until it changes. Run deterministic parsing, row sums and exact-unique matching locally; send only a small disputed packet to the model. Load document readers and domain guidance only for relevant files. A second model review is reserved for material or uncertain conclusions. This reduces repeated reading while keeping the evidence and control checks.

Compare baseline and candidate on the same files and model. Record source coverage, false matches, missed rows, account and period disagreements, money affected, user questions, model input/output tokens, wall time, peak RAM, retries and reviewer minutes. The decision metric is cost **per accepted close result**. Character count or one cheaper model run cannot prove savings or unchanged quality.

Direct connections to bank portals, shared drives and messaging services are later integration choices. The first implementation accepts local exports and host-read documents, so it can be tested without credentials or assumptions about those services.
