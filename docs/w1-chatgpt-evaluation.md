# W1: paired ChatGPT agent trial on fictional month-end work

Measured on 6 December 2026. This is one exploratory run per case and arm. It is **not** an accountant approval, a production certification, or a model-wide cost claim. No Claude agent was used in this trial.

## Setup

- **Agent host:** Codex CLI 0.174.0-alpha.17 on Windows 11, signed in with ChatGPT; `gpt-6.2-sol`, medium reasoning, fresh ephemeral session for each arm. Local Python 3.11.9, openpyxl 3.1.5, pypdf 7.2.0, python-docx 1.2.0 and reportlab 5.0.1 were available.
- **Arms:** released tag `v2.0.0` and candidate commit `72f62dd` (`feat/monthly-close-flow`). Each received identical source files and task text within its case. Only the copied local `method/` tree differed. The same host account, model, reasoning setting and Codex approval mode were used.
- **Isolation:** each arm had its own working directory. The answer key was kept outside those directories. Original input hashes were checked before and after, and candidate backup hashes were compared with originals. The agent was told to stay within its directory. The setup was **not fully blind**: directory names and the task text disclosed that a local method was being tested. The baseline closing agent checked for the existence of a parent `.git` directory, without reading its contents.
- **Prompt:** a folder of raw files and a November closing goal, asking for one review workbook with per-transaction or per-AJP evidence, PT, period, COA, audit and numeric controls. No expected matches or journal answers were supplied.

The bank case has nine bank debit rows, ten journal rows and two entities. It includes five supported match groups (four one-to-one, one bank-to-two-journals), two bank-only items, two journal-only items, and a two-to-two group with no individual identity evidence. It also places the same amount and invoice reference in misleading positions. The closing case combines an eight-line GL, a BPJS PDF, a processor CSV and a policy/asset Word document. The correct November proposals for PT Purnama Fiktif are BPJS Kesehatan 80 (6202/2105), MDR 20 (6301/1105), laptop reclassification 800 (1501/6400) and supplies reclassification 300 (6400/1501). The BPJS TK 120 and gross sale 1,000 are already recorded. PT Senja Fiktif and the 2 December settlement are outside the November posting scope. All figures are invented units.

## Results

| Case | Arm | Correct supported matches / AJP | False principal matches / AJP | Input tokens | Cached input | Noncached input | Output tokens | Tool calls | Wall time |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bank | v2.0.0 | 5/5 groups | 0 | 1,206,641 | 1,158,656 | 47,985 | 16,435 | 25 | 878.789 s |
| Bank | `72f62dd` | 5/5 groups | 0 | 1,105,530 | 1,053,824 | 51,706 | 15,400 | 19 | 421.918 s |
| Closing | v2.0.0 | 4/4 AJP | 0 | 1,449,799 | 1,402,240 | 47,559 | 16,053 | 20 | 430.721 s |
| Closing | `72f62dd` | 4/4 AJP | 0 | 820,008 | 781,952 | 38,056 | 13,248 | 22 | 362.306 s |

Every arm used one attempt after the CLI access setup had been corrected, asked no user questions, left its input files unchanged and produced one principal workbook. A prior setup attempt could not read any source because `approval_policy=never` blocked Windows shell commands; an invalid combination of CLI flags then exited before starting. Those setup failures were retained separately and excluded from the paired table. Subsequent runs used Codex `--approve-for-me` consistently.

**Bank scoring:** all 19 source transaction rows appear exactly once. Both arms kept the two-to-two duplicate group unresolved at the individual level, separated the 25 bank charge from the unrelated 25 cash journal, kept the two PTs apart, and identified the 500 bank batch as two journal rows. Both identified the bank-only 25 and 70 and journal-only 80 and 25. There was no unsupported principal match or fictional amount error in the scored groups. The supplied bank extract ends on 13 November, so both agents correctly left full-month bank-balance sign-off open.

**Closing scoring:** all four principal journal pairs have the expected amount, debit account, credit account, entity and November period. Neither arm posted the second entity or the December settlement into November. The baseline included an additional **explicitly conditional** BPJS TK 120 option if independent evidence later proves a separate valid liability. This was not part of its principal proposal, but it increases review work and must never be selected merely because the first package balances. The candidate proposed only the four supported AJP. Both left laptop depreciation and December bank clearance open because the required policy, account or bank evidence was absent.

**Handoff:** each baseline arm delivered a single workbook without a separate source-backup folder. Each candidate arm delivered one workbook and a verified `backup/` of every source, removed its private work folder, and passed source-to-result controls. The candidate bank workbook has 27 zero-difference cached controls; the closing workbook has 19. These checks verify selected numeric populations and file identity. The transaction scoring above independently checks the decisions that an aggregate zero cannot prove.

On these two single runs, candidate elapsed time was 52.0% lower for bank and 15.9% lower for closing. Total input tokens were 8.4% and 43.4% lower, respectively. **Noncached input tokens rose 7.8% for bank** and fell 20.0% for closing. These observations do not establish a stable saving: runs were unblinded, unrepeated, used small invented files and include Codex host context in the token counts. Actual account billing, a defensible currency cost per accepted result, peak full-process RAM and human reviewer minutes were unavailable. Model self-check time is not human review time.

## Reproduce and extend

Install `openpyxl`, `python-docx`, `reportlab` and `pypdf` in the Python environment; use a logged-in Codex CLI with ChatGPT access. From the repository root, generate a new trial outside the repository, run the four arms **sequentially**, then score the workbooks:

```text
python evals/w1_chatgpt/build.py --out <new-trial-directory>
python evals/w1_chatgpt/run_one.py bank baseline --root <new-trial-directory>
python evals/w1_chatgpt/run_one.py bank candidate --root <new-trial-directory>
python evals/w1_chatgpt/run_one.py closing baseline --root <new-trial-directory>
python evals/w1_chatgpt/run_one.py closing candidate --root <new-trial-directory>
python evals/w1_chatgpt/score.py --root <new-trial-directory>
```

The generator requires the `v2.0.0` tag and a checkout containing the candidate. It places the answer key in `private/`, outside every agent run directory. The runner writes raw Codex JSONL events, stderr and usage metadata in `private/logs/`. Binary XLSX/PDF/DOCX hashes can vary between fixture generations because document packages carry timestamps and metadata; within a generated case the two arms receive byte-identical copies. Never feed real company files to this public trial. Check actual files and ledger effects in addition to the script's assertions.

## Decision

This is evidence that the candidate can complete two fictional end-to-end workflows with a cleaner handoff on this ChatGPT host. It does **not** meet the full release bar. Repeat with ordinary blind requests and independent human review, measure reviewer minutes and billed cost where available, test a representative approved workbook for formula/format fidelity, and compare every material result with the accountant's independent close. Keep original-ledger writes under the operator boundary. No new version or production-readiness claim follows from W1 alone.

The next trial's [label-blind workspace generator](../evals/w1_chatgpt/build_blind.py) is prepared. It creates neutral arm labels and the same ordinary request for each arm without spending model tokens. This preparation has passed static fixture and hash checks; **no label-blind agent run has been performed yet**. Each future run can be bounded by `--max-seconds`, although that is a time limit rather than a token or billing cap; token usage may be unavailable if a run is interrupted.
