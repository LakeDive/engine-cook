# engine-cook

**Give your agent a workload, a bar and time, then let it make the engine faster.**

An agent skill that improves a query engine against [LakeDive bench](https://bench.lakedive.org) benchmarks. It runs the Engine Cook Loop: one intake, then a long autonomous loop of diagnose, change, push to your fork, measure remotely, critique and keep or revert, until the target queries meet the bar without regressions. Today the engine is Trino, the only engine LakeDive supports.

## What it needs

1. Push access to your fork of the engine (for example `github.com/<you>/trino`).
2. The LakeDive MCP server, `https://bench.lakedive.org/mcp`, signed in with your GitHub account.

Nothing is benchmarked on your machine. Every measurement is a LakeDive request: requests on the free GitHub runner profiles and all JMH requests start automatically, a few per person at a time. Results come back as unlisted runs that only you can find.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills):

```text
npx skills add LakeDive/engine-cook
```

Or copy this repository to the agent's skills folder, for example `~/.claude/skills/engine-cook`, `~/.codex/skills/engine-cook` or `.kiro/skills/engine-cook` in your engine checkout.

Add the MCP server (clients that use `mcp.json`):

```json
{ "mcpServers": { "lakedive": { "url": "https://bench.lakedive.org/mcp" } } }
```

## Quick start

In your Trino checkout:

```text
/engine-cook make TPC-H q01 and q18 faster at SF1, baseline is upstream master at the commit my branch starts from
```

The agent asks every open question once, with defaults, then works on its own. You get a short progress note after every cycle. It never opens an upstream pull request before you approve.

## The Engine Cook Loop

- **Intake.** All questions up front: engine and fork, workload, baseline, bar, guards, time, what may be pushed.
- **Target.** Target and guard queries from the LakeDive catalog, their history over releases, what others already tried, and a baseline profile.
- **Bar.** Numbers: by default CPU time at least 10% lower on the targets, each change counted only when its 95% interval excludes no change, no guard regression, no wrong results, confirmed on a `standard` or `thorough` run.
- **Rules.** Measure the engine, not the benchmark: canonical queries and settings stay untouched, no special cases, correctness first, changes maintainers could merge.
- **Pipeline.** Several candidates in flight at once in three lanes (JMH probe, quick screen, confirmation), two candidates per request, so results arrive while the next candidates are built. Subagents research other engines and papers, read profiles, implement in separate worktrees and review with zero context.
- **Change direction.** Ideas that do not pay off are dropped after two tries; after four cycles without progress the agent switches area.
- **Ready the branch.** Once the bar is met: rebased, reviewable commits (prep commits first, each one compiling), tests that fail without the change, benchmarks that cover the cases the change can hurt, a maintainer-style review until nothing blocks, and a re-confirmation of the final SHA. The review rules come from what maintainers asked for on merged upstream PRs.
- **Gate.** The agent shows you the branch, the numbers and the PR text and asks. No upstream PR, no public link, no publishing request before you approve that SHA.
- **Ship.** Only after your approval: push under the agreed name and open the PR with honest numbers and their sources.

All run state lives in `.engine-cook/` in the engine checkout (excluded from git), so a run survives context resets and can be handed to another agent.

## What's inside

```
SKILL.md                         the loop the agent follows
references/intake.md             questions, defaults, checks, the brief
references/mcp.md                LakeDive MCP tools, fields, statuses, limits
references/bar-and-noise.md      what counts as a win, presets, shared-runner noise
references/loop-and-critics.md   pipeline lanes, subagent roles, critic prompts, progress notes
references/explore.md            where to look for ideas, inside and outside the engine
references/rules.md              honesty, correctness, git and shared-resource rules
references/pr-ready.md           make the branch ready for an upstream review, rules from merged PRs
references/ship.md               gate, approval, branch, PR text
references/engines/trino.md      Trino code map, builds, JMH benchmarks, hotspots, pre-PR conventions
templates/BRIEF.md, ROUNDS.md, REQUESTS.md
```

## Adding an engine

When LakeDive supports another engine, add `references/engines/<engine>.md` with its code map, build and test commands, micro-benchmark setup, common hotspots and a "Before a pull request" section built from the engine's contribution docs and the review comments on its recent merged pull requests. The loop does not change.

## Credits

The loop structure (one intake, a numeric bar, zero-context critics, a ledger that survives resets, a gate before the final step) follows [cook](https://github.com/Leonxlnx/cook) by Leon Lin, a skill for visual builds. engine-cook applies it to engine performance work.

## License

Apache License 2.0. See [LICENSE](LICENSE).
