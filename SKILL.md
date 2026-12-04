---
name: engine-cook
description: Runs the Engine Cook Loop, a long autonomous loop that makes a query engine faster against LakeDive bench (bench.lakedive.org) benchmarks. Use it to improve an engine LakeDive supports (today Trino) on a workload such as TPC-H, TPC-DS, ClickBench, hierarchy or logistics queries, a query tag (window, many-joins, recursive, point-lookup) or a JMH micro-benchmark, especially in runs of many hours while the user is away. Trigger when the user types /engine-cook or $engine-cook, says "engine cook", "cook trino", "make trino faster on ...", "optimize this query in trino", "beat the baseline", "lakedive loop" or "let it cook" about engine performance. It runs one intake, then loops diagnose, change, push to the user's fork, remote benchmark through the LakeDive MCP server, critics and keep or revert, with several candidates in flight so it never waits idle. When the bar is met it readies a reviewable branch and holds any upstream pull request until the user approves.
---

# Engine Cook

Give your agent a workload, a bar and time, then let it make the engine faster.

This skill runs the Engine Cook Loop: one intake, then a long autonomous loop of diagnose, change, measure remotely, critique and keep or revert until the target queries meet the bar without breaking anything else. Every measurement runs on LakeDive bench, started and read through the LakeDive MCP server. Nothing is benchmarked on the developer's machine.

It needs two things and nothing else:
1. **Push access to the user's fork** of the engine (for Trino: `github.com/<user>/trino`). Candidates are commits on branches there.
2. **The LakeDive MCP server**, signed in with the user's GitHub account (tools such as `open_benchmark_issue`, `get_my_benchmark_request`). Setup and every call: `references/mcp.md`.

Free-runner requests (`gh-standard`, `gh-distributed`, every JMH request) start automatically, a few per person at a time. A run takes long (source builds plus measurements), so the loop is built to keep several candidates in flight and to do useful work while they run. It never sits and waits.

## State files

All run state lives in `.engine-cook/` in the engine checkout. These files are your memory across context resets and the handoff to any other agent. Add `.engine-cook/` to `.git/info/exclude` so it is never committed or pushed.

| Path | Holds |
|---|---|
| `.engine-cook/BRIEF.md` | Workload, baseline, bar, guards, budget, fork, permissions. Written once after intake. |
| `.engine-cook/TARGETS.md` | Target and guard queries, their baseline numbers, hotspots and hypotheses. |
| `.engine-cook/REQUESTS.md` | Every request in flight or done: issue number, kind, candidates and their SHAs, status, result token. Copy `templates/REQUESTS.md`. |
| `.engine-cook/ROUNDS.md` | The ledger of decisions, candidates and results. Copy `templates/ROUNDS.md`. |
| `.engine-cook/IDEAS.md` | Ideas not tried yet, with where they came from and expected effect. |
| `.engine-cook/results/<issue>/` | What came back: the summary markdown, the run summary JSON, plan diffs, profiles. |

## Start or resume

- `.engine-cook/BRIEF.md` exists and the run is not shipped: you are resuming. Read BRIEF, TARGETS, REQUESTS and the last two ROUNDS entries, poll every request that is not done (`get_my_benchmark_request`), then continue the loop. Do not re-ask or re-request what is in flight.
- After every context compaction, do the same before your next action.
- `.engine-cook/` holds a shipped run: move it to `.engine-cook-archive/<date>/` and start at step 1.
- No `.engine-cook/`: start at step 1.

## The Engine Cook Loop

### 1. Intake (once)

Ask every open question in one message, each with a default, so the user can answer by number or reply "defaults". Questions and defaults: `references/intake.md`.

Collect: engine and fork, the workload (benchmark, queries or tag, scale factor, layout), the baseline, the bar, guard queries, time budget, profile and preset limits, what may be pushed and where, and whether a pull request may be drafted.

Check before you start: the MCP tools answer and the user is signed in (`list_my_benchmark_requests`), you can push to the fork, and the baseline resolves. Then write BRIEF.md, ROUNDS.md and REQUESTS.md. From now on, do not ask. Decide, log the decision in ROUNDS.md and keep working.

### 2. Target

- Pick the target queries with `get_benchmark_details`, `search_queries_catalog` and `get_query_details` (per-release history shows where Trino got slower or faster before).
- Pick guard queries: the rest of the benchmark's `quick` subset plus anything that shares the code you will touch. Guards catch regressions.
- Read what others tried: `list_community_prs` and `explore_query_changes` for the same queries or tags.
- Profile the baseline early: put `profile_mode: true` on the first request. Every configuration in it is profiled, the baseline too, so you get its flame graphs and top operators without a request of its own.
- Write TARGETS.md: each target with baseline wall, CPU and input bytes, the top operators and the hottest frames, and a first hypothesis.

### 3. Bar

Write it into BRIEF.md, as numbers:
- Target metric and size: default CPU time at least 10% lower on the target queries (geomean), each counted only when its 95% interval excludes no change.
- Guards: no guard query worse by 5% or more with an interval that excludes no change. No wrong results, no new failures.
- Confirmation: the final candidate must meet the bar on a `standard` or `thorough` run, not only on `quick`.
- What counts and what is noise on shared runners: `references/bar-and-noise.md`.

### 4. Rules

Defaults unless the brief says otherwise. Full list: `references/rules.md`.
- Canonical queries, datasets, layouts and benchmark settings are never changed. A gain that only exists because of a setting is not an engine improvement.
- No special cases for benchmark table, column or query names, no hard-coded constants tuned to one dataset, no caching of results across queries.
- Correctness first: a wrong result or a new failure kills the candidate, whatever its speed.
- Changes must be ones the engine's maintainers could merge: idiomatic code, tests for new behavior, no unrelated refactors.
- Push only to the user's fork, on `engine-cook/...` branches. Never push to the upstream repository, never force-push a branch someone else uses.

### 5. Time

- Log the start time. Read the clock at every round boundary.
- Default budget: a cap of 8h for a focused target, a floor of 4h when the user asks for a long run. Done after 1h means the bar was too low or the search too narrow.
- Remote runs dominate the clock. Use the waiting time (step 6, "while it runs").
- Pace token usage if the harness shows it: about 20% of a 5h window per hour, never 100%.

### 6. Loop

The loop is a pipeline, not a sequence. At any time up to the request limit (default 3) is in flight, each carrying up to two candidates against the same baseline. Details, lanes and subagent roles: `references/loop-and-critics.md`.

Each cycle:
1. **Collect.** Poll every request that is not done. For each finished one, store the result under `.engine-cook/results/<issue>/`, read the CPU changes, guard changes, wrong results, failures and plan diffs, and run the critics on it. Mark each candidate kept, reverted or needs-confirmation in ROUNDS.md.
2. **Decide.** Best candidate so far, what the result teaches, which idea is next. User feedback first, then the target with the largest gap to the bar.
3. **Diagnose** the next focus from what you already have: plan diffs (`get_query_plan_diff`), profiles (`get_run_profiling`), operator CPU, input bytes. Write the hypothesis before changing code.
4. **Change.** Implement the candidate on its own branch (a git worktree per candidate so parallel work never collides). Compile and run the unit tests of the touched module locally if the machine can, so a broken build does not cost a remote round. Commit, push to the fork, record the SHA.
5. **Request.** Start the cheapest run that can answer the question:
   - an operator or function change: `open_jmh_issue` first;
   - a planner, reader or pushdown change: `open_benchmark_issue` on the target queries with preset `quick`;
   - a candidate that passed: a `standard` run on targets plus guards; the final one on `thorough`.
   Put two candidates in one request when they share the baseline (`more_targets`). Record the issue in REQUESTS.md.
6. **While it runs**, never wait idle: prepare the next candidate, read profiles, research ideas (`references/explore.md`), write tests, run critics on finished results, draft the pull request text. Parallel subagents do the research and the drafting; you own the ledger, the requests and every decision.
7. **Log** the cycle in ROUNDS.md and send the user a short progress note. Do not stop to wait for a reply.
8. Run the Stop check. If it fails, continue.

Never claim a number you did not read from a result. If something was not measured, write "not measured".

### 7. Change direction

- Two candidates in a row on the same idea without a significant gain: drop the idea, log why, take the next one from IDEAS.md.
- Four cycles without progress on a target: switch area (planner, execution, reader, memory, exchange, scheduling) and look outside the engine. `references/explore.md`.
- A candidate that regresses a guard is reverted at once, even if it helps the target. A later candidate may combine its idea with a fix.

### 8. Ready the branch

When the best candidate met the bar on a confirmation run with no guard regression, no wrong result and no new failure, make it reviewable before you ask anything. Details and the review rules from merged upstream pull requests: `references/pr-ready.md`; engine conventions: the "Before a pull request" section of `references/engines/<engine>.md`.
1. Rebase the candidate onto the current upstream branch as a new branch `engine-cook/<run>/pr`, and push it only to the fork.
2. Shape the commits: prep commits first, then the behavior change with its tests. Every commit compiles and passes its tests. No fixup or merge commits.
3. Clean the diff, complete the tests (every new condition has a test that fails without it) and the evidence (JMH that covers the cases the change can hurt).
4. Run the engine's pre-PR checks locally if the machine can.
5. Run the reviewer critic on the branch. Fix and repeat until `BLOCKING: none`, at most 3 rounds.
6. Re-confirm the final SHA on a `thorough` run. It must meet the bar again.
7. Write `.engine-cook/PR.md` in the engine's pull request template.

A behavior change found here is a new candidate: it goes back to Screen and Confirm. Keep other candidates in flight meanwhile. Step 8 includes a `thorough` run and review rounds: start it on the best confirmed candidate at the latest when 25% of the time cap is left.

### 9. Gate

- Send the approval message (`references/ship.md`) and wait for an explicit "yes" in chat. BRIEF.md allowing a pull request is not approval.
- Until then: no pull request to the upstream engine, no comment on upstream issues or pull requests, no push to the upstream repository, no public link, no publishing request on bench.lakedive.org.
- While you wait, keep improving and keep measuring. If you change the branch or PR.md after asking, send the new SHA, the delta and its numbers, and ask again.
- The user may ask for changes instead. Make them, go through step 8 again for what changed, and ask again.

### 10. Ship (only after approval)

Only after the user approved this SHA and this PR text: rebase again if upstream moved (re-confirm if the rebase is not trivial), push the branch to the fork under the name the user agreed to, and open the pull request from the fork if BRIEF.md allows it. Honest numbers only, with the run links. Details: `references/ship.md`.

## Stop check

Stop only when all of these are true:
- The bar is met on a `thorough` confirmation run of the final SHA of the review-ready branch (step 8).
- No guard regression, no wrong result, no new failure in that run.
- The code critic, the stats critic and the reviewer critic found no blocking problem in the final branch.
- The user approved that SHA and PR text, and what BRIEF.md allows (branch, PR) is done.

If the time cap or the usage limit comes first: finish the cycle, log it and report plainly what met the bar and what did not, with the best SHA and its run.

## Never

- Ask a question after intake, except at the Gate.
- Push to the upstream repository, or open an upstream PR before the user approved it in chat (step 9).
- Ask for approval before the branch is review-ready (step 8).
- Change benchmark queries, datasets, layouts or benchmark settings, or special-case benchmark names.
- Keep a candidate with a wrong result or a guard regression.
- Report a speedup that a confirmation run did not show, or a number you did not read from a result.
- Wait idle for a run when there is work to do.
- Put tokens, share tokens of other people or private data in anything you publish.

## Files in this skill

| File | Read when |
|---|---|
| `references/intake.md` | Step 1: questions, defaults, checks, writing BRIEF.md. |
| `references/mcp.md` | Every request and every result: the MCP tools, their fields, statuses and limits. |
| `references/bar-and-noise.md` | Steps 3 and 6: what counts as a win, presets, shared-runner noise. |
| `references/loop-and-critics.md` | Step 6: the pipeline, lanes, subagent roles, critic prompts, progress notes. |
| `references/explore.md` | When choosing what to try, and when stuck. |
| `references/rules.md` | Step 4 and before every push. |
| `references/pr-ready.md` | Step 8: commits, tests, evidence and review rules that make the branch ready for an upstream pull request. |
| `references/ship.md` | Steps 9 and 10: gate, pull request, honest numbers. |
| `references/engines/trino.md` | Working on Trino: code map, builds, tests, JMH modules, common hotspots. |
| `templates/BRIEF.md`, `templates/ROUNDS.md`, `templates/REQUESTS.md` | At the start of a run: copy into `.engine-cook/`. |
