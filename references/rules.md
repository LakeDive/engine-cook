# Rules

Read before every push. Each rule protects either the honesty of the numbers or the user's standing with the engine's maintainers.

## Measure the engine, not the benchmark

- Never change LakeDive's canonical queries, answer sets, datasets, layouts or benchmark settings, and never ask for a variant or setting just to make a number move. If the user's goal is a setting (a new default), that is a different, explicit brief.
- No code that recognizes benchmark tables, columns, query shapes or dataset sizes. No constants tuned until one dataset looks good.
- No result caching across queries, no precomputation outside the engine, nothing that works only because the benchmark runs the same query several times.
- A change that wins by doing less work must still return exactly the same result. LakeDive checks answers; also think about inputs it does not cover.

## Correctness before speed

- A wrong result, a differing result set, a new failure or a timeout kills the candidate, whatever its speed.
- Every kept candidate gets unit tests for the behavior it changes, in the engine's test framework and style.
- Do not weaken or delete existing tests to make a candidate pass.

## Changes maintainers can merge

- Follow the engine's code style, structure and naming. Small, focused diffs; no drive-by refactors.
- No public SPI or API changes, no changed config defaults, no new dependencies unless the brief allows them.
- New config properties or session properties only when the behavior must be switchable, documented like existing ones.
- Commit messages in the engine's convention. For Trino: imperative subject of at most 50 characters, no prefix tags,
  a short body that says why.
- No AI attribution in commits or pull request text (no `Co-authored-by` or `Assisted-by` trailer for a model or
  tool) unless the user asks for it.
- Before the Gate, the branch meets `references/pr-ready.md`.

## Git and remotes

- Push only to the user's fork, only to branches under the run's prefix (`engine-cook/<run>/...`).
- Never push to the upstream repository, never force-push a branch you did not create in this run, never rewrite the user's own branches.
- Each candidate is a commit with a full SHA in REQUESTS.md before it is measured. Never measure a branch name.
- Keep `.engine-cook/` out of every commit (`.git/info/exclude`).

## LakeDive and shared resources

- Free runners are shared by everyone. Open only the requests the brief needs, fill them (two candidates per request), and stay under the per-person limit.
- Unlisted result links are private to the user. Do not post them anywhere public without the user's approval.
- Do not ask for publishing or a maintainer's approval; that happens after the Gate, by the user.

## Honest reporting

- Every number in a progress note, PR text or summary comes from a result you read, with its request number.
- Report what did not work and what was not measured.
- Say the size of the effect plainly: "CPU -12% geomean on 6 TPC-H queries at SF1 on a 4-vCPU shared runner" and not "much faster".
