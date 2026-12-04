# Bar and noise

## What counts as a win

A query counts as faster only when the change is at least 5% and its 95% bootstrap interval excludes no change. This is the rule LakeDive's summary uses for "Significant changes" and "Significant CPU time changes"; use the summary's lists, not your own arithmetic on medians.

The bar in BRIEF.md has three parts:
1. **Target:** the geomean of the target metric over the target queries improves by the stated amount, and most target queries are in the significant list. One big winner and many unchanged queries is a smaller result than it looks; say so.
2. **Guards:** no guard query in the significant-slower list, no change in "wrong results", no new entries under "Failures" or "Result sets differ".
3. **Confirmation:** the final SHA meets 1 and 2 on a `standard` or `thorough` run. A `quick` run screens candidates; it never confirms one.

## Which metric to trust

The free GitHub runners are shared cloud VMs. On them:
- **CPU time** (`total_cpu_ms`) is the most stable timing metric. Default target metric.
- **Bytes read from storage** (`physical_input_bytes`) is exact. A drop means pruning or pushdown works better; it is a strong signal on its own.
- **Plan changes** are exact. A plan change explains a timing change, or warns that a timing change has another cause.
- **Wall time** differences under about 10% are often noise. Report wall time, but do not decide on it alone.
- Peak memory is per query and noisy; use it to check that a change does not trade CPU for memory.

## Presets and when to use them

| Stage | Preset | Queries | Why |
|---|---|---|---|
| Screening a candidate | `quick` | the target queries only | Cheap; tells you whether there is any effect and whether results are still correct. |
| Keeping a candidate | `standard` | targets + guards | Two alternating rounds; the intervals become meaningful. |
| Final confirmation | `thorough` | targets + guards (or `all` if the brief asks) | Four alternating rounds for effects near 5 to 10%. |
| Operator or function change | JMH | the matching benchmark | Minutes of noise-free signal before any query run. |

Two candidates in one request share the runner and the baseline, so their comparison with each other is fair. Results of different requests run on different machines; compare each candidate with the baseline of its own request, never across requests.

## Reading a result honestly

- Write down the hypothesis and the expected effect before the result arrives. Compare with it.
- A gain on the target together with a plan change: check the plan diff. Is the new plan better for a reason that generalizes, or did a cost estimate tip over for this dataset?
- A gain on the target without a plan change and without an input change: the effect is in execution. Check that the profile moved where you expected (`get_run_profiling`).
- A gain that appears only at SF1: re-check at SF10 if the profile allows it. Fixed costs dominate small data.
- A significant change on a query the candidate should not affect: suspect noise first. Repeat in the next request before acting on it.
- JMH better, queries unchanged: the function is not on the critical path for these queries. Log it; it may still be worth shipping if the user's goal is the function.

## Calibration

If the user gives an estimate ("this looks like noise to me") or a maintainer comments on a result, log it in ROUNDS.md and let it change how strict you are. Their knowledge of the engine and the runners beats your reading of one run.
