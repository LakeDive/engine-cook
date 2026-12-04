# The LakeDive MCP server

Every measurement goes through the LakeDive MCP server at `https://bench.lakedive.org/mcp`. It signs the user in with GitHub (OAuth), opens benchmark and JMH request issues on `LakeDive/bench` under the user's own account, and reads the results back.

## Setup

Add the server to the agent's MCP configuration as a remote (streamable HTTP) server with the URL `https://bench.lakedive.org/mcp`. The first call to a tool that needs a sign-in opens the GitHub sign-in. Example for clients that use `mcp.json`:

```json
{ "mcpServers": { "lakedive": { "url": "https://bench.lakedive.org/mcp" } } }
```

Self-hosted LakeDive installations use their own URL. The tools are the same.

## What runs where

| Request | Runs on | Starts | Limit |
|---|---|---|---|
| `open_benchmark_issue`, profile `gh-standard` | free GitHub runner, 4 vCPU, 16 GB, one Trino node | automatically | up to 3 targets (baseline + 2 candidates) |
| `open_benchmark_issue`, profile `gh-distributed` | same runner, coordinator + 2 workers | automatically | up to 2 targets |
| `open_benchmark_issue`, profile `colab-highmem` | Google Colab, 8 vCPU, 50 GB | after a maintainer approves | do not use it in an unattended run |
| `open_jmh_issue` | free GitHub runner | automatically | baseline + 1 change |

- Each person can have about 3 automatically started requests in flight (benchmark and JMH together; the operator may set another number). A request beyond that is not started; the bot comments on the issue, and editing the issue later starts it. Plan around the limit: never open a request you cannot afford to wait for.
- Auto-started runs are untrusted code to LakeDive: they get a read-only token, nothing they build is cached for others, and their results are never public. Every source build therefore takes its full time. The baseline image may be cached if a trusted run built it before.
- Scale factors on `gh-standard`: TPC-H 1 and 10, TPC-DS 1 and 10, ClickBench 1 and 10, hierarchy 1, logistics 1 and 10. On `gh-distributed`: 1 only.
- Presets: `quick` (1 warmup, 3 runs, 1 round), `standard` (1 warmup, 5 runs, 2 alternating rounds), `thorough` (2 warmups, 5 runs, 4 alternating rounds).
- How long a run takes is not fixed: a source build of each new commit plus the measurements. Measure it on the first request and write it into BRIEF.md.

## Targets

- Candidates: `github:<fork owner>/trino@<full commit SHA>`. Always the SHA, never the branch name: the branch moves when you push the next candidate, and the ledger must say exactly what was measured.
- Baseline: `github:trinodb/trino@<sha>`, `pr-base:N` (the merge base of a pull request), or a release number. Keep it fixed for the whole run.
- Several candidates in one request: `baseline` + `change` + `more_targets` (space separated). They are measured in alternating rounds on the same runner, which is the fairest comparison you can get.

## Starting a benchmark run

`open_benchmark_issue` fields:

| field | use |
|---|---|
| `description` | Required. What the candidates change, one or two sentences. Shown in the report. |
| `title` | Short, e.g. `engine-cook: hash join probe, c03 c04`. |
| `baseline`, `change`, `more_targets` | As above. |
| `benchmark` | `tpch`, `tpcds`, `clickbench`, `hierarchy`, `logistics`. |
| `scale_factor` | `"1"`, `"10"`, `"100"` (string). |
| `profile` | `gh-standard` unless the brief says otherwise. |
| `preset` | `quick`, `standard`, `thorough`. |
| `queries` | `all`, `quick`, `tag:<name>`, or ids `q01,q06,q17`. |
| `match` | Optional regex over the SQL, e.g. `avg\s*\(`. |
| `layouts` | Comma separated, empty = the benchmark's default. |
| `variants`, `access_control` | Leave at `defaults` unless the target is about them. |
| `profile_mode` | `true` adds a profiled pass per configuration after the measurements: flame graphs, operator CPU, GC and S3 counters. Longer run. |

It returns `issue_number`. Write it into REQUESTS.md at once.

## Starting a JMH run

`open_jmh_issue` fields: `description`, `baseline`, `change`, `module` (Maven artifactId, e.g. `trino-main`), `benchmark` (JMH include regex, e.g. `BenchmarkBlockSerde.deserialize`), optional `params` (`type=BIGINT,VARCHAR nullRate=0.0`), `warmup` (5), `iterations` (8), `rounds` (3), `iteration_time` (`1s`), `benchmark_source` (`change`: both builds run the change's benchmark classes, so a new benchmark in the candidate works).

The result is a table per benchmark and parameter: both medians and the change with a 95% interval, marked better or worse only when the interval excludes no change. Mind the mode: `thrpt` higher is better, `avgt` lower is better.

## Following a request

- `get_my_benchmark_request(issue_number)` returns `status`, `kind`, `validation_summary` (what the bot will run, or what is wrong), `workflow_url`, `results` (the posted summary markdown) and, for benchmark runs, `unlisted_token`.
- Status values: `pending_approval` (not started: over the per-person limit, or a profile that needs a maintainer; close it and open a new request once one of yours finished), `invalid` (fix the fields and open a new request), `approved_queued`, `running`, `done_unpublished`, `done_published`, `failed`, `closed`.
- `list_my_benchmark_requests` lists all of the user's requests with their status. Use it after a context reset to rebuild REQUESTS.md if needed.
- Poll at cycle boundaries, not in a tight loop: one call per open request every 10 to 15 minutes of work is enough.
- `failed`: read the `results` markdown and the workflow log link. A build failure means the candidate does not compile in the release image's JDK; fix and push a new SHA. A failure of every configuration may be infrastructure; retry once with a new request, then log it.

## Reading a benchmark result

With the `unlisted_token` from `get_my_benchmark_request`:
- The `results` markdown (summary.md) is the authority on significance: the table per configuration (total, CPU, geomean vs baseline, ok, errors, wrong results), **Significant changes** and **Significant CPU time changes** (at least 5% and the 95% interval excludes no change), **Bytes read from storage changed**, **Failures**, and **Result sets differ**.
- `get_unlisted_run_summary(share_token, include_queries: true, only_changed: true)` gives the configuration ids (`configurations[].id`), totals, per-query medians and plan changes as JSON.
- `compare_configs(share_token_a, config_a: <baseline id>, config_b: <candidate id>, metric: "cpu")` gives the geomean, per-tag impact, top improvements and regressions. Also try `metric: "input"`, `"wall"`, or Trino metrics such as `planning_ms`.
- `get_query_plan_diff(share_token_a, config_a, config_b, query)` shows how the plan changed.
- `get_run_profiling(share_token)` for runs with `profile_mode`: top operators by CPU, JMX deltas and flame graph URLs per configuration.

Store what you read under `.engine-cook/results/<issue>/` (the summary markdown and the JSON you used), so a later agent does not need to fetch it again.

## Research tools (no sign-in needed)

- `list_benchmarks`, `get_benchmark_details(benchmark, subset/tag/search, include_sql)`, `get_query_details(benchmark, query)` (canonical SQL and the history over releases).
- `search_queries_catalog(tag/search, search_sql: true)` to find every query that uses a construct.
- `list_published_runs`, `get_run_summary(run_id)`, `list_community_prs`, `explore_query_changes(direction, tag, plan_changed_only)` for what others measured.

## What not to do with it

- Do not open requests for configurations the brief does not need; each one uses shared free runner time and the user's limit.
- Do not edit a request issue to change it. Open a new one, so every result maps to exactly one set of SHAs.
- Do not share an unlisted link outside the user's channels. Do not ask for publishing; that is a maintainer's decision after the Gate.
