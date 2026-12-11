# B0G — Container image

## Scope
- Dockerfile (multi-stage, non-root, pinned base digest), hadolint clean; gunicorn (API + built SPA), access logs in JSON.
- `make build`; app service added to `deploy/compose.yml`.

## Acceptance criteria
- `make build` then `docker compose up` serves `/healthz` → `{"status":"ok","version":"<sha>"}`.
- `make lint` runs hadolint.

## Handoff notes
- `Dockerfile`: 3 stages (node builds `web/dist`, uv builds `.venv`, slim runtime), base images pinned by digest, runs as uid 10001. `make build` tags `nilda:<short sha>` and `nilda:local`; `GIT_SHA` is a build arg.
- `nilda/gunicorn_conf.py` (`-c python:nilda.gunicorn_conf`): binds `0.0.0.0:8000`, `WEB_CONCURRENCY` workers (default 2), JSON logging via `nilda.logging.LOGGING`, control socket disabled (non-root user has no home). Gunicorn's own access log is silenced; the `request` line from `RequestIdMiddleware` is the access log.
- `deploy/compose.yml`: `db` (postgres 18.7) and `app` (`NILDA_IMAGE`, default `nilda:local`). `SECRET_KEY`, `ALLOWED_HOSTS`, `POSTGRES_PASSWORD` are required, no defaults. Migrations are not run by the image yet; B0I/B0J deploy steps run them.
- `make lint` runs hadolint (pinned in `mise.toml`).
- Local check: `SECRET_KEY=x POSTGRES_PASSWORD=x ALLOWED_HOSTS=localhost docker compose -f deploy/compose.yml up -d`, then `curl localhost:8000/healthz`.
