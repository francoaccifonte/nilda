# B0G — Container image

## Scope
- Dockerfile (multi-stage, non-root, pinned base digest), hadolint clean; gunicorn (API + built SPA), access logs in JSON.
- `make build`; app service added to `deploy/compose.yml`.

## Acceptance criteria
- `make build` then `docker compose up` serves `/healthz` → `{"status":"ok","version":"<sha>"}`.
- `make lint` runs hadolint.

## Handoff notes
