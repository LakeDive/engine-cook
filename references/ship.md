# Gate and ship

## Before asking for approval

Have all of this ready, then send one message:
- The best confirmed candidate: SHA, branch, the confirming request number and its unlisted link.
- The numbers: target geomean change of the target metric, how many target queries changed significantly, guard result, wrong results (must be 0), input bytes and plan changes if any.
- What else was tried and why it was dropped, in three to five lines.
- The diff size and the tests added.
- The critics' verdicts.
- `.engine-cook/PR.md`: the draft pull request text.
- The question: "May I open the pull request?" (or whatever BRIEF.md says the final step is).

Keep working while you wait: more confirmation on another scale factor or `gh-distributed`, more tests, smaller diff.

## Preparing the branch

1. Rebase the candidate onto the current upstream branch. If the rebase is not trivial, confirm again on the rebased SHA.
2. Squash fix-up commits into commits a reviewer can read, each one compiling and passing its tests.
3. Run the touched modules' tests locally if the machine can; otherwise say they were not run.
4. Push the final branch to the fork under a clean name the user agrees with (for example `faster-hash-join-probe`).

## The pull request text

```markdown
## Description
[What the change does and why it is faster, in plain words. The mechanism, not adjectives.]

## Benchmarks
LakeDive bench, [benchmark] SF[N], [profile] ([hardware]), [preset]: [request link or unlisted link if the user
agrees to share it].

| metric | baseline | change |
|---|---|---|
| CPU time, geomean of [N] target queries | | [-x.x% [CI]] |
| [other metric] | | |

[Significant per-query changes, from the summary. Guards: [result]. Wrong results: 0.]
[JMH, if run: benchmark, mode, change with interval.]

## Tests
[What was added.]

## Release notes
[As the engine's template asks.]
```

Rules for the text:
- Only numbers from confirming runs, each with its source. Name the hardware: a 4-vCPU shared runner is not a production cluster.
- Say what was not measured (other scale factors, distributed, other connectors).
- Do not mention the agent run, critics or internal ledgers unless the user wants to.

## After shipping

- Move `.engine-cook/` to `.engine-cook-archive/<date>/` only when the user says the run is over.
- Delete reverted candidate branches on the fork only if BRIEF.md allows it.
- Final note to the user: what shipped, where, the numbers, and the ideas left in IDEAS.md for a next run.
