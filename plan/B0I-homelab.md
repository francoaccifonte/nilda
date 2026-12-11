# B0I — Homelab environment

## Scope
- `deploy/compose.homelab.yml`: app, postgres, caddy.
- `make deploy ENV=homelab` (Docker context over SSH): pull image, `compose up -d`, run migrations, smoke-check `/healthz`.

## Acceptance criteria
- `https://<homelab host>/healthz` returns `{"status":"ok","version":"<sha>"}`.

## Handoff notes
