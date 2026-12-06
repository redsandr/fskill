# Charts of the measured results

Every chart below redraws figures already published in the docs, with the source named under it. Nothing here is a new measurement. Redraw them with `python tools/charts.py`. [Bahasa Indonesia](grafik.md) · [Release history](release-history.md)

## Paired evaluation

Claude Haiku ran the same 12 cases once with and once without fskill. The largest change is in proof and review artifacts, at the cost of about 23% more tokens and roughly twice the time. These results predate the 2.0 operator workflow. [Full table and limits](evidence-and-cost.md#2-akurasi-efektivitas-dan-keandalan)

![Paired bars: corrections proven 0 of 5 against 5 of 5; evidence sheets 0 of 12 against 12 of 12; payroll summaries without names 0 of 2 against 2 of 2; planted causes 90% against 95%; no false findings in 12 of 12 for both. Cost card: plus 23% agent tokens, 50 to 113 seconds per case.](../assets/charts/evaluation.svg)

## Repeated case

One case run ten times per set while 1.3.2 and 1.4.0 were prepared. Every set matched 30 of 30 facts; the difference is in hard rules and proposal proof. Ten runs per set is a small sample. [Audit of these grades](benchmarks.md#earlier-march-model-evaluation)

![Ten blocks per row. Haiku with the approval gate 8 of 10 rules and 9 of 10 proofs; with the preflight note 9 and 10; with the --out instruction 10 and 10; Sonnet with the --out instruction 8 and 9.](../assets/charts/repeated-case.svg)

## Readers

2.0 selects the requested sheet before it reads rows. On an eight-tab workbook, reading the first tab fell from 2.127 to 0.891 seconds and peak Python allocations from 15.93 to 2.67 MiB, with identical output. [Method](benchmarks.md#reader-performance)

![Two panels of paired bars for six inputs, seconds and peak Python MiB, v1.4.0 against v2.0.0. Selecting one tab of a four- or eight-tab workbook roughly halves the time; reading all tabs takes the same time with less memory.](../assets/charts/readers.svg)

## CLI pilot

The installed 2.0 CLI on Windows at 5,000 and 20,000 rows per tab. All four operations stayed inside the budget set before the run: a median of 5 or 20 seconds by size and under 512 MiB. Preview writes a full workbook copy and is the heaviest step. [Method](evidence-and-cost.md#3-benchmark-skala) · [Trials](../evals/benchmarks/2026-12-05-cli-scale.json)

![Paired bars for find, inventory, tie and preview at two sizes, with dashed budget lines at 20 seconds and 512 MiB. The largest values are 9.714 seconds for inventory and 145.1 MiB for preview at 20,000 rows.](../assets/charts/cli-scale.svg)

## Chat output

Since 1.2.0, `tie` prints the first 20 differences and keeps the rest in the run log. On 400 differing keys the output fell from 24,165 to 1,438 characters while all 400 markers stayed in the log. Character counts are a context proxy, not billed tokens. [Evaluation log](../evals/RESULTS.md)

![Two bars: 24,165 characters before 1.2.0 and 1,438 after, a 94% reduction.](../assets/charts/tie-output.svg)

## Releases

21 tags in seven days. [Release history](release-history.md)

![Step chart of cumulative releases from 29 November to 5 December 2026.](../assets/charts/releases.svg)
