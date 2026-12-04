# Intake

One message, every open question, a default for each. The user should be able to answer in two minutes or reply "defaults" and leave. After this message you do not ask again until the Gate.

## Before you ask

- Read what the user gave you: the prompt, a pull request or branch they named, an issue, a slow query, a filled `templates/BRIEF.md`. Do not ask what is already answered.
- Look at the engine checkout: which repository, which branch, which remote is the user's fork (`git remote -v`). If the checkout has uncommitted work that is not yours, ask before touching it.
- Keep the user's words. Do not add goals they did not ask for. "Make TPC-DS faster" is a workload, not a license to rewrite the optimizer.
- If the user already said they are leaving ("decide everything"), do not send questions. Use the defaults, note them in BRIEF.md and start.

## Questions and defaults

Number the questions and ask only the open ones.

| # | Question | Default when unanswered |
|---|---|---|
| 1 | Which engine, which checkout, which fork? | Trino. The current directory. The remote that is not `trinodb/trino` and that you can push to. |
| 2 | What should get faster? A benchmark, a query tag, named queries, or a JMH benchmark? | Required. If the user has no idea yet, see "No target yet". |
| 3 | Benchmark, scale factor and layout? | The benchmark of the named queries, SF1, the benchmark's default layout. SF10 only when the target is CPU-bound and the profile allows it. |
| 4 | Baseline? | The upstream commit the work starts from, as `github:trinodb/trino@<sha>` (a fixed SHA, never a moving branch). For an existing pull request: `pr-base:N`. |
| 5 | Bar? | CPU time at least 10% lower (geomean of the target queries, each significant), no guard query 5% or more worse, no wrong results. |
| 6 | Guard queries? | The benchmark's `quick` subset plus queries that share the touched code. |
| 7 | Time budget: a cap or a floor? | A cap of 8h. A floor of 4h if the user asks for a long run. |
| 8 | Cluster profile and presets? | `gh-standard` (free, starts automatically). `quick` for screening, `standard` to confirm, `thorough` for the final run. `gh-distributed` once if the change touches exchanges or distributed planning. |
| 9 | May I push to the fork, and under which branch prefix? | Yes, `engine-cook/<run name>/...` on the fork only. Never upstream. |
| 10 | At the end: a branch only, a draft PR on the fork, or an upstream PR? | A clean branch and a PR description in `.engine-cook/PR.md`. An upstream PR only after the user approves at the Gate. |
| 11 | Anything off limits (modules, public APIs, config defaults)? | No public SPI changes, no changed config defaults, no new dependencies. |

End the message with: "If you have anything else, tell me now. After this I work without asking until I have a result to show you."

## Checks before the first request

Run these and fix what fails before you write the brief:
- `list_my_benchmark_requests` answers: the MCP server is connected and the user is signed in. If it says SSO is required, ask the user to sign in (this is still intake).
- `git push --dry-run <fork> HEAD:refs/heads/engine-cook/check` succeeds.
- The baseline SHA exists upstream (`git ls-remote https://github.com/trinodb/trino <sha>` or `git cat-file -e <sha>`).
- The chosen benchmark, scale factor, layout and queries exist for the profile: `get_benchmark_details` and the profile's scale factors in `references/mcp.md`.
- Count the user's requests in flight (`list_my_benchmark_requests`, status `approved_queued` or `running`). They share the per-person limit with this run.

## No target yet

When the user wants "something faster" without a target:
- Look for real regressions first: `get_query_details` for the release history of queries, `explore_query_changes` with `direction: slower`, and the latest release-watch runs (`list_published_runs` with `kind: release`).
- Look at tags where the engine is weak: compare tag impacts with `compare_configs` on a recent release run.
- Offer 3 to 5 targets, one line each, with why each one is promising and how big the possible gain is. Pick together. This is still intake.

## Writing BRIEF.md

Copy `templates/BRIEF.md` to `.engine-cook/BRIEF.md` and fill it in right after the answers. Keep it short. Every line steers the run; leave out what does not apply.
