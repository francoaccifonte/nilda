# B0H — CI

## Scope
- GitHub Actions: `make lint test` on PRs; on `master`, after manual approval, build + push image tagged with git sha
  (`ghcr.io/<owner>/nilda:<git-sha>`).

## Acceptance criteria
- A PR shows a green `make lint test` run.
- Approving the `image` job of a `master` run pushes `ghcr.io/<owner>/nilda:<git-sha>`.

## Handoff notes
- `.github/workflows/ci.yml`: job `check` (PRs and `master`) runs `make setup` + `make lint test` via `jdx/mise-action`; job `image` (push to `master`, after `check`; waits for approval via the `image` environment, which requires the repo owner as reviewer and allows only `master`: run page → Review deployments → Approve) logs in to ghcr with `GITHUB_TOKEN` and runs `make push IMAGE=ghcr.io/<owner>/nilda`. Actions pinned by commit SHA.
- `make push IMAGE=<repo>`: `docker buildx build` for `linux/amd64,linux/arm64`, tag `<IMAGE>:<short sha>` (same short sha as `make build` and `/healthz`), `--push`. Dockerfile `web` stage runs on `$BUILDPLATFORM` so pnpm doesn't run under QEMU.
- `actionlint` and `shellcheck` (needed by actionlint) are pinned in `mise.toml`; `make lint` runs actionlint.
- The ghcr package is private by default: B0I/B0J hosts must `docker login ghcr.io` to pull, or the package must be made public.
- CI does not deploy; `make deploy` stays local.
