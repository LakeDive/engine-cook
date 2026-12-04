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

## Before a pull request

Use with `references/pr-ready.md` in step 8. Trino's `AGENTS.md`, `.github/DEVELOPMENT.md` and
https://trino.io/development/process.html win where they differ. Read them again at step 8; they change.

Checks to run on the changed modules (`mvnd`; use `./mvnw` with the same arguments if `mvnd` is missing):
- Format: `mvnd airstyle:format`, then `mvnd airstyle:check`.
- Static checks and Javadoc: `mvnd verify -DskipTests -P ci -pl <changed modules>`.
- Error Prone: `mvnd clean test-compile -Dair.check.skip-all=true -P errorprone-compiler -pl <changed modules>`.
- Tests of the touched classes: `mvnd test -Dair.check.skip-all=true -pl <module> -Dtest=<TestClass>`.
- A changed `pom.xml`: `mvnd sortpom:sort`. A new file: license header (`mvnd license:format`), and a trailing
  newline in every text file.
- JMH benchmarks are compiled with `-Dmaven.compiler.proc=full`; without it the benchmark classes are missing or
  stale.

What CI enforces (it fails the pull request):
- Commit subject: capitalized, imperative, no trailing period, at most 50 characters (hard limit 60). No `Iceberg:`
  style prefix. Body wrapped at 72 characters (hard limit 79).
- No `Co-authored-by` or `Assisted-by` trailer crediting an AI model or tool. No `fixup!`, `squash!` or `amend!`
  commits. No merge commits; rebase instead.
- Every commit, not only the head, compiles (`check-commit` job).
- Closing keywords in the description ("fixes #123") only on a `- ` or `* ` list item line.
- The upstream pull request also needs the user's signed CLA. That is the user's step; mention it at the Gate.

Commits, as Trino maintainers ask in review:
- Refactors, renames, helper extraction and static imports in separate commits before the functional change. Fix a
  pre-existing bug in its own commit.
- Commit body: one short sentence of why, or none if the subject says it. Keep JMH numbers in the body of the commit
  they belong to. Reviewers flag bodies of 100 words or more.
- Review fixes are amended into the commit they belong to. A docs change can go into the commit it documents.

Code style (`.github/DEVELOPMENT.md`, "Code Style", and recurring review comments):
- No streams, ternaries beyond trivial ones, or string formatting in hot paths.
- Guava immutable collections; `var` only when the type is obvious.
- No abbreviations. Avoid a `get` prefix unless the class is a bean.
- Errors users can see: `TrinoException` with an error code. Internal invariants: `verify`, `checkState`,
  `checkArgument`.
- `requireNonNull` on constructor arguments that are stored, unless the constructor dereferences them right away.
- Static imports for `Math.*`, Guava helpers and test assertions, as the surrounding code does.
- New Javadoc in Markdown form (`///`).
- No `default` branch in a switch that should cover every enum value.
- Exact or saturating arithmetic (`Math.addExact`, `multiplyExact`, `Ints.saturatedCast`) for sizes and ranges.

Tests:
- Test classes `final` and package-private, test methods without `public`. AssertJ assertions (`isZero()`,
  `isSameAs`). No mocking libraries. Text blocks for multi-line SQL.
- Optimizer rules: a `Test<RuleName>` with the rule tester, for shapes where the rule fires and where it does not.
  Planner changes that move costs: the `Test*CostBasedPlan` tests show plan changes; update their expected plans
  only when the change explains them.
- Iceberg: one end-to-end case in `BaseIcebergConnectorTest` at most (it runs for every catalog and format); main
  coverage in unit tests. Write test data files as new data files, not by overwriting files in place.
- Parquet: extend the existing column reader tests and benchmarks (`AbstractColumnReaderBenchmark`) before adding
  new ones.
- Do not add `@Disabled` tests or `@Execution` annotations without a reason.

Configuration and docs:
- Config properties use dashes, session properties snake_case. Every `@Config` has a `@ConfigDescription`, every
  session property a description.
- A new config property gets `Test*Config` cases (`testDefaults`, `testExplicitPropertyMappings`) and a docs entry,
  for example in `docs/src/main/sphinx/admin/properties-optimizer.md` or `properties-task.md`, or in the connector's
  page.
- Vector API code keeps the scalar path, is gated by config and hardware detection, has a test that both paths agree
  and JMH on AMD, ARM and Intel. LakeDive runners cover one architecture; say so.

Pull request text: the template has `## Description`, `## Additional context and related issues` and
`## Release notes` with three options. A suggested release note goes under the section of the affected component
(`## General`, `## Iceberg connector`, ...) as `* Improve performance of ... ({issue}`N`)`, with property names in
backticks. Internal changes with no user-visible effect: "not user-visible". Trino maintainers often run their own
TPC-H and TPC-DS benchmarks on large clusters before merging; say plainly that the LakeDive numbers come from a
small shared runner.

## Settings LakeDive uses

LakeDive records every effective setting in the result (`config_diff` in the run summary). Benchmarks may set engine settings they need (the hierarchy benchmark sets `task_concurrency: 4`, `query.max-stage-count: 10000`, `max_recursion_depth: 29`). Those are the same for baseline and candidates. Do not try to win by changing them; a better default is its own brief.
