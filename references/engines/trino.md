# Trino

LakeDive runs Trino on Apache Iceberg tables (Parquet files on S3-compatible storage, an Iceberg REST catalog). What you change in Trino is measured through the Iceberg connector and the Parquet reader, single node on `gh-standard` and coordinator plus two workers on `gh-distributed`.

## Read first

- The checkout's own `AGENTS.md` and `.github/DEVELOPMENT.md` (building, code style, configuration and session properties, commit rules). Follow them over anything here when they differ.
- `.github/pull_request_template.md` for the PR text, and the commit message policy that CI checks.

## Where things live

| Area | Path (under the repository root) |
|---|---|
| Operators: hash aggregation, joins, top-N, window, exchange, filter and project | `core/trino-main/src/main/java/io/trino/operator/` (`join/`, `aggregation/`, `window/`, `exchange/`) |
| Group-by and join hash tables | `operator/FlatGroupByHash.java`, `operator/FlatHash.java`, `operator/BigintGroupByHash.java`, `operator/join/` |
| Generated code for expressions and hash strategies | `core/trino-main/src/main/java/io/trino/sql/gen/` |
| Planning and optimizer rules | `core/trino-main/src/main/java/io/trino/sql/planner/` (`iterative/rule/` has the rules, `optimizations/` the older optimizers, `PlanOptimizers.java` the order) |
| Cost and statistics | `core/trino-main/src/main/java/io/trino/cost/` |
| Dynamic filters | `sql/planner/LocalDynamicFiltersCollector.java`, `operator/DynamicFilterSourceOperator.java`, `server/DynamicFilterService.java` |
| Scheduling and splits | `core/trino-main/src/main/java/io/trino/execution/` (`scheduler/`), `split/` |
| Blocks, pages, types | `core/trino-spi/src/main/java/io/trino/spi/` (`block/`, `type/`) |
| Parquet reader | `lib/trino-parquet/src/main/java/io/trino/parquet/` (`reader/`, `reader/decoders/`, `reader/flat/`, `predicate/`) |
| Iceberg connector: metadata, splits, pruning, page sources | `plugin/trino-iceberg/src/main/java/io/trino/plugin/iceberg/` (`IcebergMetadata`, `IcebergSplitSource`, `IcebergPageSourceProvider`) |
| Session and config properties | `SystemSessionProperties.java`, `FeaturesConfig.java`, `sql/planner/OptimizerConfig.java` |

## Building and testing locally

You do not benchmark locally, but compiling and running the touched module's tests before a push saves a remote round.
- Build one module and what it needs: `./mvnw -pl :trino-main -am -DskipTests install` (slow the first time). If `mvnd` is installed, use it as `AGENTS.md` describes.
- Run one test class: `./mvnw -pl :trino-main test -Dtest=TestHashAggregationOperator` (add `-Dair.check.skip-all` to skip the static checks while iterating).
- Format: `airstyle:format` as `AGENTS.md` describes; CI checks it.
- If the machine cannot build Trino in reasonable time, say so in BRIEF.md and rely on the remote build; a compile error then shows up as a `failed` request.

LakeDive builds each candidate with the JDK of the matching release image (`-DskipTests`, static checks skipped), so code that needs a newer JDK than the release image fails there.

## JMH benchmarks that exist

Trino keeps JMH benchmarks in the test sources. Find them with `find . -name 'Benchmark*.java' -path '*src/test*'`. Most are in `trino-main` (module `trino-main`) and `trino-parquet`; some in `trino-spi`, `trino-orc` and `trino-iceberg`. Examples:

| Area | Module | Benchmark |
|---|---|---|
| Group-by hash | `trino-main` | `BenchmarkGroupByHash` |
| Hash aggregation | `trino-main` | `BenchmarkHashAndStreamingAggregationOperators` |
| Hash join build and probe | `trino-main` | `BenchmarkHashBuildAndJoinOperators` |
| Filter and project | `trino-main` | `BenchmarkPageProcessor`, `BenchmarkScanFilterAndProjectOperator`, `BenchmarkColumnarFilter` |
| Top-N, window, sort | `trino-main` | `BenchmarkTopNOperator`, `BenchmarkWindowOperator`, `BenchmarkPagesSort` |
| Exchange and serialization | `trino-main` | `BenchmarkPartitionedOutputOperator`, `BenchmarkPagesSerde`, `BenchmarkBlockSerde` |
| Dynamic filters | `trino-main` | `BenchmarkDynamicFilterSourceOperator`, `BenchmarkDynamicPageFilter` |
| Planner | `trino-main` | `BenchmarkPlanner`, `BenchmarkReorderChainedJoins` |
| Parquet decoding | `trino-parquet` | `BenchmarkIntColumnReader`, `BenchmarkLongColumnReader`, `BenchmarkBinaryColumnReader`, `BenchmarkNestedColumnReader` |
| Parquet predicates | `trino-parquet` | `BenchmarkTupleDomainParquetPredicate` |

If no benchmark covers the changed code, add one to the candidate (with `benchmark_source: change`, both builds run it) or skip the Probe lane.

## Common hotspots on LakeDive workloads

Starting points, not answers; confirm each with the profile of your own targets.
- TPC-H and TPC-DS: hash aggregation and hash join probe loops, partial aggregation that does not reduce, dynamic filters that arrive after the probe-side scan started, join order on many-way joins, decimal arithmetic, Parquet decoding of dictionary-encoded strings.
- ClickBench: one wide table; scans, string functions (`LIKE`, `regexp`), `count(DISTINCT)`, top-N with large group counts.
- Hierarchy: recursive CTEs expanded per level; planning time and stage counts dominate (`planning_ms`), thousands of stages and threads.
- Logistics: access control with OPA (row filters, column masks, metadata queries); planning and authorization calls dominate (`opa_requests` per query).

## Settings LakeDive uses

LakeDive records every effective setting in the result (`config_diff` in the run summary). Benchmarks may set engine settings they need (the hierarchy benchmark sets `task_concurrency: 4`, `query.max-stage-count: 10000`, `max_recursion_depth: 29`). Those are the same for baseline and candidates. Do not try to win by changing them; a better default is its own brief.
