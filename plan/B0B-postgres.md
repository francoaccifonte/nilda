# B0B — Postgres

## Scope
- `deploy/compose.yml` with postgres 18 for local development.
- Django connects via `DATABASE_URL`; pytest-django runs against Postgres.
- `/healthz` checks DB.

## Acceptance criteria
- With Postgres up, `/healthz` returns `{"status":"ok","version":"<sha>"}`.
- With Postgres down, `/healthz` returns 503.
- `make setup lint test` passes on a clean clone.

## Handoff notes
