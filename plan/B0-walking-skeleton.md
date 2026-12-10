# B0 — Walking skeleton

## Scope
- Repo layout per `plan/README.md`; `mise.toml`, `pyproject.toml`, `uv.lock`, `web/pnpm-lock.yaml`, `.terraform.lock.hcl` committed.
- Django project with `accounts` app stub, settings from env, `/healthz` (checks DB, returns JSON with git sha).
- Ninja JSON API at `/api/v1/`; React SPA (Vite) in `web/`, built into the same image and served by Django.
- `tach.toml` declaring apps, allowed dependencies and `public/` interfaces; `tach check` in `make lint`.
- i18n: `react-i18next` (`en`, `es-AR`) and Django gettext; lint fails on literal UI strings.
- structlog JSON logging with `request_id` middleware; gunicorn access logs in JSON.
- Base page rendered through the design system (`web/src/components/`: tokens, base layout, button, card components).
- Dockerfile (multi-stage, non-root, pinned base digest), hadolint clean.
- `deploy/compose.yml` + homelab and aws overrides: app, postgres 18, caddy, scheduler (supercronic, empty crontab).
- Terraform `infra/aws/`: state bootstrap documented as a one-time `make bootstrap`; VPC (default or minimal),
  EC2 t4g.small + EIP + SG (80/443), instance role (SSM, CloudWatch logs, S3 backup prefix, SSM params read),
  CloudWatch log group (30d), S3 backup bucket (private, encrypted, lifecycle 30d), budget alert,
  alarm on failed health check. `default_tags`.
- Nightly `pg_dump` (scheduler) → S3 on AWS, → mounted volume on homelab; `make backup` / `make restore`.
- GitHub Actions: `make lint test` on PRs; on `master` build + push image tagged with git sha.
- `make deploy ENV=homelab|aws` runs migrations and smoke-checks `/healthz`.

## Acceptance criteria
- `make setup lint test` passes on a clean clone.
- `https://<aws host>/healthz` and `https://<homelab host>/healthz` return `{"status":"ok","version":"<sha>"}`.
- Switching language to Español changes the home page text.
- An import of another app's non-`public` module, or a literal UI string, makes `make lint` fail.
- A request's log line in CloudWatch carries `request_id`; the same id is returned in the `X-Request-ID` header.
- `make plan ENV=aws` shows no diff after apply.
- A backup file appears in S3 after the scheduled run; `make restore` restores it into a fresh DB.
- Budget alert and health alarm exist (visible in `terraform state list`).

## Handoff notes
