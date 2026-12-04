# AGENTS.md: working on engine-cook

This repository is an agent skill, not a program. Agents read `SKILL.md` and the files it points to and follow them
while they improve a query engine against LakeDive bench. Read this before changing anything; `README.md` is the
user-facing overview.

## What the skill must keep true

1. **Measure remotely, through LakeDive.** Every measurement is a request through the LakeDive MCP server
   (`references/mcp.md`). The skill never benchmarks on the developer's machine.
2. **Only two dependencies.** Push access to the user's fork and the LakeDive MCP server. Do not add steps that need
   other accounts, secrets or local benchmark infrastructure.
3. **Honest numbers.** A gain counts only when it is at least 5% and its 95% interval excludes no change (the rule
   LakeDive's summary uses). Every number names the request it came from.
4. **Measure the engine, not the benchmark.** Canonical queries, datasets, layouts and benchmark settings are never
   changed; no special cases for benchmark names (`references/rules.md`).
5. **Never idle, never unbounded.** Several candidates in flight, at most the per-person request limit; the agent
   works while runs are in flight and polls at cycle boundaries.
6. **A gate before anything public.** No upstream pull request, public link or publishing request before the user
   approves.

## Repository map

```
SKILL.md                         entry point: frontmatter (name, description = when to trigger) and the loop
references/intake.md             questions, defaults, checks, the brief
references/mcp.md                LakeDive MCP tools, fields, statuses, limits
references/bar-and-noise.md      what counts as a win, presets, noise
references/loop-and-critics.md   pipeline lanes, subagent roles, critic prompts, progress notes
references/explore.md            where to look for ideas
references/rules.md              honesty, correctness, git and shared-resource rules
references/pr-ready.md           make the branch ready for an upstream review, rules from merged PRs
references/ship.md               gate, approval, branch, PR text
references/engines/<engine>.md   one per engine LakeDive supports (today trino.md)
templates/                       files the agent copies into .engine-cook/ at the start of a run
scripts/check.py                 the CI check (frontmatter, links between files)
```

## Keeping it in sync with LakeDive

`references/mcp.md` describes the tools of the LakeDive MCP server (`LakeDive/bench`, `mcp/src/index.ts`): tool
names, request fields, status values, profiles, scale factors, presets and limits. When the server changes, update
this file in the same week and say which bench commit it matches in the pull request. Tool and field names in the
skill must exist on the server; check them against `tools/list` of `https://bench.lakedive.org/mcp`.

`references/engines/trino.md` names paths and JMH benchmarks in Trino. Check them against a current Trino checkout
when you edit them.

## Writing style

The text is instructions for an agent working alone for hours. It must be unambiguous.
- Short sentences, one instruction each, imperative mood. Name the tool, the field, the file.
- Numbers instead of adjectives (a 5% threshold, 3 requests, 10 to 15 minutes).
- `SKILL.md` stays the short, complete loop; detail goes into `references/`, and SKILL.md links to it.
- The frontmatter `description` decides when the skill triggers: keep the trigger phrases and the scope in it, and
  keep it under 1024 characters.
- No em dashes. No marketing words.

## Changing the repository

`main` is protected: every change, also from maintainers and agents, goes through a pull request.

1. Branch from an up-to-date `main`. Never commit to `main` directly.
2. Run `python3 scripts/check.py` (no dependencies besides Python 3.10+). It must pass.
3. Open a pull request that says what behavior of the agent changes and why. If the change follows a real run,
   say what happened in that run.
4. The `check` job must pass. Merge with squash.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the human-facing version.
