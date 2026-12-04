# Brief: [run name]

Engine: [Trino]. Checkout: [path]. Fork: [github.com/<user>/trino] (remote [name]). Branch prefix: engine-cook/[run]/
Workload: [benchmark] SF[1], layout [default], profile [gh-standard].
Targets: [q01, q03, ...] ([why these]).
Guards: [quick subset minus targets, plus ...].
Baseline: [github:trinodb/trino@<sha> / pr-base:N], fixed for the whole run.
Bar: [CPU] at least [10]% lower, geomean of the targets, each counted only when significant. No guard 5% or more
worse (significant). 0 wrong results, 0 new failures. Confirmed on [standard / thorough].
Lanes: JMH for operator and function changes; screen on quick; confirm on standard; final on thorough.
Request limit: [3] in flight (shared with the user's other requests).
Time: [cap 8h / floor 4h]. Started: [timestamp]. One remote run takes about: [measure on the first request].
Usage: [5h window, about 20% per hour, never 100%].
Off limits: [no public SPI changes, no config default changes, no new dependencies].
Local build: [can compile and test trino-main / cannot build locally].
Final step: [branch + PR.md / draft PR on the fork / upstream PR after approval].
Permissions: push to fork [yes], delete reverted branches at the end [no], upstream PR [only after approval in
chat of the review-ready SHA and PR.md; this line alone is not approval].
User's words: "[the key lines of the prompt, verbatim]"
