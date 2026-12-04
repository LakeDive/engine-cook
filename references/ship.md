# Gate and ship

The order is fixed: ready the branch (`references/pr-ready.md`), then the Gate, then Ship. Ship never starts before
the user approved in chat. A "yes" in BRIEF.md to an upstream pull request is permission to ask, not approval.

## Before asking for approval

Ask only when the branch is review-ready: step 8 of `SKILL.md` is done, the reviewer critic returned
`BLOCKING: none` (or you list what is left), and the final SHA was re-confirmed. Then send one message:
- The review-ready branch on the fork: name, final SHA, the upstream SHA it is rebased on, and its commits (one line
  each).
- The confirming request of that SHA, its number and its unlisted link.
- The numbers: target geomean change of the target metric, how many target queries changed significantly, guard
  result, wrong results (must be 0), input bytes, peak memory and plan changes if any.
- JMH rows if the change has a probe, including the rows that got slower or did not change.
- What else was tried and why it was dropped, in 3 to 5 lines.
- The diff size, the tests added and the result of the mutation check.
- The critics' and the reviewer's verdicts, and every review item you declined with its reason.
- What was not measured or not run locally.
- `.engine-cook/PR.md`: the full pull request text.
- The question, naming the SHA: "May I open the pull request from `<fork>:<branch>` at `<sha>` with this text?" (or
  whatever BRIEF.md says the final step is).

Log in ROUNDS.md: approval asked, time, SHA.

## While you wait

- Keep working: confirmation on another scale factor or `gh-distributed`, more tests, a smaller diff, the next
  candidate.
- Do not open, draft or announce anything upstream. Do not post links.
- If you change the branch or PR.md, run step 8 again for the change, then send the new SHA, what changed and its
  numbers, and ask again. An approval covers only the SHA and text it was given for.
- If the user asks for changes, make them on the review-ready branch, run step 8 for them, and ask again.

## After approval: ship

1. Check that the approved SHA is the branch head. If not, stop and ask again.
2. Fetch upstream. If the upstream branch moved, rebase. If the rebase has conflicts or touches the changed files,
   run the engine's pre-PR checks and a confirmation run on the new SHA, and tell the user the new SHA and numbers
   before opening.
3. Push the branch to the fork under the name the user agreed to (for example `faster-hash-join-probe`). Never push
   to the upstream repository.
4. Open the pull request from the fork with the approved PR.md text, only if BRIEF.md allows it. Otherwise give the
   user the branch and PR.md and stop.
5. Log in ROUNDS.md: approved at, PR link, final SHA.

## The pull request text

Use the engine's pull request template (for Trino, `.github/pull_request_template.md`: Description, Additional
context and related issues, Release notes). Fill it like this:

```markdown
## Description
[What the change does and why it is faster, in plain words. The mechanism, not adjectives.]
[When it helps and when it does not. Every behavior the pull request changes.]

## Additional context and related issues
Benchmarks: LakeDive bench, [benchmark] SF[N], [profile] ([hardware]), [preset]: [request link or unlisted link if
the user agrees to share it].

| metric | baseline | change |
|---|---|---|
| CPU time, geomean of [N] target queries | | [-x.x% [CI]] |
| [peak memory or planning time, if the change can affect it] | | |

[Significant per-query changes, from the summary, including the ones that got worse. Guards: [result].
Wrong results: 0.]
[JMH: benchmark, mode, every parameter row with its change and interval.]
Not measured: [other scale factors, distributed, other connectors].
Tests: [what was added].

## Release notes
[The option the template asks for. A note scoped to where the change helps, or "not user-visible".]
```

Rules for the text:
- Only numbers from confirming runs of the final SHA, each with its source. Name the hardware: a 4-vCPU shared
  runner is not a production cluster.
- Say what was not measured.
- No history of attempts, no review history. Do not mention the agent run, critics or internal ledgers unless the
  user wants to.
- Closing keywords ("fixes #123") only on a list item line, if the engine checks that.

## After shipping

- Move `.engine-cook/` to `.engine-cook-archive/<date>/` only when the user says the run is over.
- Delete reverted candidate branches on the fork only if BRIEF.md allows it.
- Final note to the user: what shipped, where, the numbers, and the ideas left in IDEAS.md for a next run.
- Review comments on the upstream pull request: answer or change code only when the user asks you to. Then amend the
  commit each comment belongs to, and re-measure if behavior changed.
