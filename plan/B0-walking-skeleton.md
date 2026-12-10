# B0 — Walking skeleton

## Scope
- Repo layout per `plan/README.md`; `mise.toml`, `pyproject.toml`, `uv.lock`, `web/pnpm-lock.yaml`,
  `.terraform.lock.hcl` committed.
- Django project with empty `accounts`, `catalog`, `journal`, `planning` apps (each with `public/`),
  `tach.toml` declaring modules, allowed dependencies and `public` interfaces; `tach check` in `make lint`.
- Ninja API at `/api/v1/` with `GET /api/v1/version`; `/healthz` (checks DB, returns git sha); OpenAPI schema
  generated to `web/src/api/` by `make api-client` (CI fails if stale).
- React SPA (Vite) served by whitenoise from the same image; home page shows the API version.
- Design system base in `web/src/components/`: tokens, layout, button, card, with tests.
- i18n wired end to end: `react-i18next` with `en` + `es-AR`, language switcher, `eslint-plugin-i18next`
  no-literal-string, missing-key test; Django `LocaleMiddleware` + gettext for `en` + `es`.
- structlog JSON logging with `request_id` middleware; same id in `X-Request-ID` response header.
- Dockerfile (multi-stage: pnpm build → Python runtime; non-root; pinned base digests), hadolint clean.
- `deploy/compose.yml` + homelab and aws overrides: app, postgres 18, caddy, scheduler (empty crontab).
- Terraform `infra/aws/`: one-time `make bootstrap` for state bucket; EC2 t4g.small + EIP + SG (80/443),
  instance role (SSM, CloudWatch logs, S3 backup prefix, SSM params read), log group (30 d),
  backup bucket (private, encrypted, lifecycle 30 d), budget alert, health alarm, `default_tags`.
- Nightly `pg_dump` → S3 (AWS) / volume (homelab); `make backup` / `make restore`.
- GitHub Actions: `make lint test` on PRs; on `master` build + push image tagged with git sha.
- `make deploy ENV=homelab|aws` migrates and smoke-checks `/healthz`; Playwright smoke opens the home page.

## Acceptance criteria
- `make setup lint test` passes on a clean clone.
- `/healthz` on AWS and homelab returns `{"status":"ok","version":"<sha>"}`; the SPA home page loads on both.
- Switching language to Español changes the home page text; reload keeps the choice.
- Adding `from apps.catalog.models import X` inside `apps/journal` makes `make lint` fail.
- A hard-coded English string in a React component makes `make lint` fail.
- A request's CloudWatch log line carries the `request_id` returned in `X-Request-ID`.
- `make plan ENV=aws` shows no diff after apply; budget alert and health alarm exist.
- A backup appears in S3 after the scheduled run; `make restore` restores it into a fresh DB.

## Handoff notes
