# Contributing to engine-cook

engine-cook is an agent skill that makes a query engine faster against [LakeDive bench](https://bench.lakedive.org).
Contributions that make the loop more reliable, more honest or better at finding gains are welcome.

## Good contributions

- **Lessons from real runs.** Where did the agent get stuck, waste requests, misread a result or report something
  wrong? Describe the run and change the instruction that caused it.
- **Engine knowledge.** Better code maps, hotspots and JMH benchmarks in `references/engines/trino.md`, or a new
  `references/engines/<engine>.md` when LakeDive supports another engine.
- **Ideas for the search.** Sources and techniques for `references/explore.md`.
- **Keeping up with LakeDive.** Updates to `references/mcp.md` when the MCP server's tools or limits change.

Changes to the bench itself (benchmarks, profiles, the MCP server) belong in
[LakeDive/bench](https://github.com/LakeDive/bench).

## Pull requests

`main` is protected. Every change, from anyone, goes through a pull request.

1. Fork the repository (or branch, if you have write access) from an up-to-date `main`.
2. Make the change. Follow the writing style in [AGENTS.md](AGENTS.md#writing-style): short, imperative,
   concrete, no adjectives where a number fits.
3. Run `python3 scripts/check.py`. It checks the `SKILL.md` frontmatter and that every file the skill refers to
   exists.
4. Open the pull request: what the agent will do differently, why, and the run or source that shows it.
5. CI must pass. A maintainer reviews and merges with squash.

## Rules that do not change

These protect the honesty of the numbers and the user's standing with engine maintainers; pull requests that
weaken them are not merged:
- measurements only through LakeDive, with the significance rule of its summary;
- no changes to canonical queries, datasets or benchmark settings, no special cases for benchmark names;
- no upstream pull request, public link or publishing request without the user's approval;
- push only to the user's fork.

## Security

Report problems privately to `security@lakedive.org`, not in a public issue.

## License

By contributing you agree that your contribution is licensed under the [Apache License 2.0](LICENSE).
