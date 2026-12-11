# B0B — Postgres

## Scope
- Postgres 18 via `mise.toml`; local cluster in `.pgdata/` started by `make db`.
- Django connects via `DATABASE_URL`; pytest-django runs against Postgres.
- `/healthz` checks DB.

## Acceptance criteria
- With Postgres up, `/healthz` returns `{"status":"ok","version":"<sha>"}`.
- With Postgres down, `/healthz` returns 503.
- `make setup lint test` passes on a clean clone.

## Handoff notes
