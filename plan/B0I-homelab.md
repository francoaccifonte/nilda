# B0I — Homelab environment

## Scope
- `deploy/compose.homelab.yml`: app, postgres. TLS: the host's Nginx Proxy Manager.
- `make deploy ENV=homelab` (over SSH): pull image, `compose up -d`, run migrations, smoke-check `/healthz`.

## Acceptance criteria
- `https://<homelab host>/healthz` returns `{"status":"ok","version":"<sha>"}`.

## Handoff notes
- `make deploy ENV=homelab` runs `deploy/homelab.sh`: deploys HEAD (clean tree; its `ghcr.io/francoaccifonte/nilda:<sha>` must be published, i.e. the `master` CI `image` job approved). Reads `HOMELAB_SSH` and `HOMELAB_HOSTNAME` from `.env.deploy`.
- Compose runs on the host in `~/nilda` (project `nilda`); secrets stay there in `.env`, generated on first deploy.
- App publishes port 8030; NPM proxy host `nilda.holasoyfranco.com` forwards to it.
- One-time on the host: `docker login ghcr.io` with a `read:packages` token.
