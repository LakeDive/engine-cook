# Loop and critics

## The pipeline

A remote run takes long. The loop keeps work flowing in lanes so that results arrive while the next candidates are being built, and nobody waits.

| Lane | What runs | Request | Typical use |
|---|---|---|---|
| Probe | JMH of the touched function or operator | `open_jmh_issue` | Is the micro-level change faster at all? |
| Screen | target queries, `quick` | `open_benchmark_issue` | Does it move the targets, and are results still correct? |
| Confirm | targets + guards, `standard` or `thorough` | `open_benchmark_issue` | Does it meet the bar without regressions? |

Rules for the lanes:
- Never more requests in flight than the per-person limit (default 3; `references/mcp.md`). Keep one slot free for a confirmation when a candidate looks good.
- Fill each benchmark request: on `gh-standard`, baseline plus two candidates. Pair candidates that answer related questions (two variants of the same idea, or an idea and the same idea plus a fix).
- A candidate moves from Probe to Screen to Confirm only when the previous lane showed what it should. JMH can be skipped for planner, reader and pushdown changes; Screen cannot be skipped.
- Every candidate has a branch `engine-cook/<run>/cNN` and a full SHA in REQUESTS.md before any request names it.

## While a run is in flight

Pick from this list in order. There is always something to do.
1. Collect and analyze any finished result (plan diffs, profiles, critics).
2. Build the next candidate: implement, compile, run the module's unit tests, push.
3. Write or improve tests for the kept candidates (correctness cases the benchmark does not cover: nulls, empty inputs, overflow, all types the code path handles).
4. Research the next ideas (`references/explore.md`) and add them to IDEAS.md with source and expected effect.
5. Re-read the profile of the weakest target and write a sharper hypothesis.
6. Draft `.engine-cook/PR.md` for the best candidate, and start the review-ready branch once it is confirmed (`references/pr-ready.md`).

If nothing on the list is possible (for example you wait for the very first baseline profile and have no code to read), read the code path of the target query end to end and write what you learn into TARGETS.md.

Polling: check every open request at each cycle boundary, about every 10 to 15 minutes of work. If the harness offers a timer or background notification, use it; never block in a sleep loop.

## Subagents

You are the owner: you keep the ledger, open every request, decide what is kept and talk to the user. Subagents get a narrow task, the files they may touch and a done condition.

| Role | Task | Gets | Must not |
|---|---|---|---|
| Researcher | Find how other engines, papers or past PRs solve the target's bottleneck; return 3 to 5 ideas with sources and expected effect | the target query, its profile summary, the hotspot | change code |
| Profiler reader | Turn a result into a diagnosis: where the time went, what changed vs the baseline, what the plan diff means | the stored result files | open requests |
| Implementer | Build one candidate in its own git worktree, compile, run tests, commit | the idea, the files it may change, the base SHA | push to anything but its candidate branch, open requests |
| Test writer | Add unit tests for a kept candidate | the diff | change the candidate's behavior |
| Code critic | Review the diff with zero context | only the diff and the rubric | see your notes or the numbers |
| Stats critic | Judge whether the result supports the claim | only the summary markdown and the claim | see the code |
| Reviewer critic | Review the review-ready branch as an upstream maintainer would (step 8) | the commits (`git log -p` of the branch since upstream), the draft PR.md and `references/pr-ready.md` | see your notes, the ledger or earlier review rounds |

Run researchers and implementers in parallel; they work on separate worktrees and branches. Integrate their output yourself. A subagent's claim of "faster" means nothing until a request shows it.

## Critics

Fresh context, no history, no access to your reasoning or scores. At least one code critic and one stats critic for every candidate that reaches Confirm. Ask a different model if the harness offers one.

Code critic prompt:

```text
You review a change to a query engine for the first time. You see only this diff.
Answer:
1. Correctness: inputs or states where this returns a different result than before (nulls, empty, overflow,
   concurrency, types, spilling, cancellation). Be concrete.
2. Generality: does it help only one dataset or query shape? Look for constants, special cases, names.
3. Mergeability: would the engine's maintainers accept it? Style, tests, public API changes, config changes.
4. Risk: what could regress elsewhere.
End with BLOCKING: <list> or BLOCKING: none.
```

Stats critic prompt:

```text
You check a performance claim for the first time. You see only the benchmark summary below and the claim.
Rules: a query changed only if the change is at least 5% and its 95% interval excludes no change.
Answer:
1. Does the summary support the claim? Count target queries that improved significantly, unchanged, worse.
2. Any guard regression, wrong result, failure or differing result set?
3. Could noise, a plan flip or a dataset effect explain the gain instead of the change?
4. What run would settle remaining doubt?
End with VERDICT: supported / not supported / needs another run.
Claim: [claim]
```

A BLOCKING item from the code critic or "not supported" from the stats critic stops the candidate until fixed and re-measured. Log raw critic output in `.engine-cook/results/<issue>/critics.md`.

Reviewer critic prompt (step 8, on the review-ready branch; a fresh reviewer each round):

```text
You are a maintainer of this engine reviewing a pull request for the first time. You see the commits with their
messages and diffs, the pull request text and the review rules below. Review like the maintainers do:
1. Scope: hunks not needed for the claim, unrelated changes, parts with no measured gain, size.
2. Commits: prep commits separate from the behavior change, each commit compiles on its own, no fixups or merge
   commits, messages in the engine's format with a short why.
3. Correctness: overflow, nulls, NaN, types and precisions, error semantics, concurrency, failure paths, memory
   accounting and release.
4. Tests: name each new condition that no test would catch if it were flipped or removed; missing edge cases.
5. Evidence: does the benchmark cover the cases the change can hurt; is every threshold explained.
6. Design: right layer, reuse of existing code, SPI or config changes, cost of the optimization itself.
7. Style: the engine's conventions, naming, comments, hot-path code.
8. Pull request text: accurate, scoped release note, no unsupported claim.
Write each finding as a review comment: file and line, what to change, why. Mark nits as "nit:".
End with BLOCKING: <list> or BLOCKING: none.
Rules: [contents of references/pr-ready.md and the "Before a pull request" section of the engine file]
```

Log each round in `.engine-cook/results/review.md`: the findings, and for each one "done" or a one-line reason to
decline. A decline is fine when it rests on evidence (hot-path cost, the code is not touched by the change, the case
cannot occur); say which.

## Keep, revert, combine

- Keep: met its lane's goal, no correctness problem, critics clear. Its branch stays; the next candidates may build on it.
- Revert: no significant gain after Screen, any wrong result, any guard regression, or a BLOCKING item that cannot be fixed. Delete nothing; mark it reverted with the reason.
- Combine: two kept candidates that touch different code can be stacked into one candidate and confirmed together. Their gains do not simply add; measure.
- "Best so far" in ROUNDS.md always points at a confirmed SHA, never at an unconfirmed one.

## Progress note

After every cycle, without pausing:

```text
Cycle 6, 3.2h in (cap 8h). In flight: #812 screen c07 c08, #815 JMH c09.
Done: #806 confirm c05: CPU -14.2% geomean on 6 target queries (5 significant), guards clean, 0 wrong results.
Best: c05 (sha 1a2b3c4) confirmed. Critics: no blocking items.
Next: c07 tries the same idea for the left join probe; c09 checks the hash function in JMH.
```

Send it with what the harness offers, then continue in the same turn.

## Long runs

- REQUESTS.md and ROUNDS.md are the handoff. After a reset, a new agent must be able to continue from them and the MCP results alone.
- Keep the fork tidy: candidate branches only under the run's prefix; delete reverted branches at the end only if the brief allows it.
- When the user writes "continue", run the next cycle. Do not answer with a recap.
