# Engine cook ledger: [run name]

Copy this to `.engine-cook/ROUNDS.md` at the start of a run. Keep the header current. Add one cycle entry per cycle, newest at the bottom. Every number names the request it came from.

Started: [YYYY-MM-DD HH:MM, timezone]
Time: cap [8h] | floor [none]
Bar: [CPU -10% geomean on targets, guards clean, 0 wrong results, confirmed on standard]
Best so far: [cNN @ sha], confirmed by #[issue] ([preset]): [target change], guards [clean]
PR ready: branch [engine-cook/run/pr @ sha] on upstream [sha] | commits [n] | reviewer [BLOCKING: none / list] | re-confirmed by #[issue] [no]
Gate: approval asked [no] for [sha] | approved [no] | PR [not opened]

## Decisions

Made without asking, one line each.
- [time] [decision], because [reason]

## User feedback inbox

Exact words. Close an item only when a result proves it.
- [time] "[quote]" | [open / done, proof: #issue]

## Candidates

| id | branch @ sha | idea | based on | lanes passed | state | why |
|---|---|---|---|---|---|---|
| c01 | engine-cook/run/c01 @ [sha] | [one line] | baseline | probe, screen | kept / reverted / in flight | [result and request] |

---

## Cycle [NN]

Time: [start] to [end] | elapsed [h]
Collected: #[issue] ([lane], [candidates]) -> [result in one line each]
Critics: code [BLOCKING: none / list] | stats [VERDICT]
Focus: [target and idea], because [feedback / largest gap / new evidence]
Hypothesis: [what should change, in which metric, by about how much]
Built: [cNN @ sha]: [what changed, files]
Local checks: [compiled, tests run: ... / not run, why]
Opened: #[issue] ([lane], [candidates], [preset])
In flight after this cycle: [list]
While waiting: [research, tests, drafts done]
Not checked: [what, and why]
Progress note sent: [time]
Stop check: bar [no] | guards [no] | critics [no] | PR ready [no] | approved [no] -> [continue / ready the branch / gate / stop at cap]
Next: [ ]
