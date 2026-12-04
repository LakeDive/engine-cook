# Requests: [run name]

Copy this to `.engine-cook/REQUESTS.md`. One row per request, added the moment the request is opened, updated at every poll. Candidates are full SHAs on the fork; the baseline is the same in every row unless noted.

Baseline: [github:trinodb/trino@<sha>]
Limit: [3] in flight. In flight now: [n]

| issue | kind | lane | candidates (branch @ sha) | benchmark / module | queries / benchmark regex | preset | profile_mode | opened | status | token | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|
| #[n] | benchmark | screen | c03 engine-cook/run/c03 @ [sha]; c04 ... @ [sha] | tpch SF1 | q01,q03,q18 | quick | no | [time] | running | | |
| #[n] | jmh | probe | c05 ... @ [sha] | trino-main | BenchmarkGroupByHash | – | – | [time] | done_unpublished | – | c05 +8.1% thrpt [+6.0, +10.2] |

Status values: pending_approval, invalid, approved_queued, running, done_unpublished, done_published, failed, closed.
The token is the `unlisted_token` from `get_my_benchmark_request`; results are stored under `.engine-cook/results/<issue>/`.
