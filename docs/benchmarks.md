# Reader performance and March evaluation audit

## Reader performance

Baseline was v1.4.0 on Windows with CPython 3.11.9 and openpyxl 3.1.5. The reader refactor was measured on generated files with 4,000 data rows and 12 columns per sheet. Each time is a median of five fresh processes. A separate trial measured peak Python allocations with `tracemalloc`. Output row counts and SHA-256 hashes matched in all cases.

| Input and selection | Seconds before → after | Peak Python MiB before → after |
|---|---:|---:|
| XLSX, one tab | 0.266 → 0.258 | 2.65 → 2.63 |
| XLSX, four tabs, first | 1.063 → 0.533 | 8.35 → 2.69 |
| XLSX, four tabs, last | 1.034 → 0.525 | 8.35 → 3.00 |
| XLSX, eight tabs, first | 2.127 → 0.891 | 15.93 → 2.67 |
| XLSX, four tabs, read all | 1.063 → 1.062 | 8.35 → 4.57 |
| CSV control | 0.012 → 0.012 | 4.26 → 4.25 |

![Reader benchmark, v1.4.0 against v2.0.0: seconds and peak Python MiB for six inputs.](../assets/charts/readers.svg)

The timing covers decoding and hashing results, excluding fixture creation and Python startup. Python allocations exclude process-wide memory. These tests cover source reading and do not measure reconciliation, formula-heavy production workbooks, or Excel preview and replacement. A selected sheet is still materialized in memory. Use the [benchmark script](../tools/benchmark_readers.py) with a checkout of v1.4.0 and the checkout to compare.

## End-to-end CLI scale pilot

![End-to-end CLI pilot at 5,000 and 20,000 rows per tab, with the budget lines.](../assets/charts/cli-scale.svg)

A separate Windows pilot measured find, inventory, tie, and preview through the installed v2.0 CLI. It includes Python startup and logging and reports process peak working set. No baseline version was timed on this pilot. [Results and method](evidence-and-cost.md#3-benchmark-skala) · [Individual trials](../evals/benchmarks/2026-12-05-cli-scale.json)

To reproduce on Windows, use Python 3.11 with openpyxl installed and a new output directory:

```text
python tools/benchmark_pilot_windows.py <new-results-directory> <path-to-installed-fcheck.py>
```

## Earlier March model evaluation

The stored CSV skill runs from v1.4.0 record all mandatory checks passing in 10/10 Haiku 5.5 and 8/10 Sonnet 5.5 runs. Both matched 30/30 checks, representing the same three facts repeated ten times. The grader missed one Sonnet approval request because of its wording. One other Sonnet run lacked proof for its proposal.

The stored control labeled CSV included an XLSX in all ten workspace manifests and scored 29/30 on the saved grades. An older table in the [evaluation log](../evals/RESULTS.md) lists 26/30. Treat that format comparison as unmatched until it is rerun on identical file sets. These results cover one fixture and predate the v2.0 operator handoff.
