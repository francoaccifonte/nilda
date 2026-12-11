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
- `DATABASE_URL` is required (`nilda/settings.py`); the Makefile defaults it to the local cluster.
- `make db` creates/starts a native cluster in `.pgdata/` (trust auth, user/db `nilda`); `test`, `run`, `shell` depend on it. Stop it with `mise exec -- pg_ctl -D .pgdata stop`.
- `/healthz` returns 503 `{"status":"error",...}` on `DatabaseError`.
- The image (B0G) and deploy environments (B0I, B0J) must provide Postgres 18 and `DATABASE_URL`.
