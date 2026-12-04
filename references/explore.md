# Where to look for ideas

The obvious hot operator is where everyone looks first. When it does not give, or to find bigger gains, search wider. Record every idea in IDEAS.md with its source, the targets it should help and the expected effect, before trying it.

## Inside the engine, beyond the hot operator

Look at the whole life of the target query, in this order of usual payoff:
1. **Bytes read.** Partition and file pruning, row-group and page skipping with min/max statistics, bloom filters, dynamic filters reaching the scan in time, column pruning through nested types. Check `physical_input_bytes` and the Iceberg split counts first.
2. **The plan.** Join order and distribution (broadcast vs partitioned), cardinality estimates on filters and joins, aggregation pushdown, predicate pushdown through projections and outer joins, redundant exchanges, decorrelation of subqueries, reuse of common subexpressions and CTEs. Use the plan diff and the canonical SQL.
3. **The reader.** Decoding of Parquet or ORC pages, dictionary handling, lazy loading of columns, batch sizes, vectorized paths for the common types.
4. **Execution.** Hash table layout and probe loops, aggregation states, partial vs final aggregation, sort and top-N, window frames, expression evaluation and generated code, null handling, branch-heavy loops.
5. **Memory and GC.** Allocation per row (the allocation flame graph), object churn in builders, array resizing, retained sizes that trigger spilling or revocations.
6. **Exchange and serialization.** Page serialization, compression choice, buffer sizes, the number of exchanges.
7. **Scheduling and planning time.** Split generation, task concurrency, stage scheduling, planning time on many-join or recursive queries (`planning_ms`).

## Outside the engine

- **Other engines.** How DuckDB, Velox (Presto native), DataFusion, ClickHouse, Spark and Photon handle the same construct: their source, their design docs, their issue trackers. Name the file or PR you learned from.
- **Papers.** Join and aggregation algorithms (radix partitioning, adaptive aggregation, robust join ordering), predicate caching, vectorized vs compiled execution, sideways information passing. Prefer techniques with a known implementation.
- **The engine's own history.** Upstream pull requests and issues about the same operator or rule, including closed and reverted ones: why they stalled tells you what reviewers will ask.
- **LakeDive history.** `list_community_prs` and `explore_query_changes` for changes others measured on the same queries or tags; `get_query_details` for releases where a target got slower (a regression to bisect is often the cheapest gain).
- **Related fields.** Compilers (loop transformations, branch elimination), databases on other storage (columnar index structures), systems work on caches and memory allocators.

## When stuck

- Re-read the profile at full detail: self time, not total time; the allocation profile, not only CPU.
- Change the scale factor in your head: what dominates at SF10 or SF100 that does not at SF1?
- Remove the change and explain the baseline's behavior completely. A gap in that explanation is the next idea.
- Pick the target with the least progress and ask a researcher subagent for five ideas from other engines only.
- Switch area after four cycles without progress (SKILL.md, step 7).
