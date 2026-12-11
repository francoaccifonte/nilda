# B0H — CI

## Scope
- GitHub Actions: `make lint test` on PRs; on `master` build + push image tagged with git sha
  (`ghcr.io/<owner>/nilda:<git-sha>`).

## Acceptance criteria
- A PR shows a green `make lint test` run.
- A merge to `master` pushes `ghcr.io/<owner>/nilda:<git-sha>`.

## Handoff notes
