# B0I — Homelab environment

## Scope
- `deploy/compose.homelab.yml`: app, postgres, one-shot `migrate`. TLS: the host's Nginx Proxy Manager.
- `make deploy ENV=homelab`: create/update the Portainer stack `nilda`, smoke-check `/healthz`.

## Acceptance criteria
- `https://<homelab host>/healthz` returns `{"status":"ok","version":"<sha>"}`.

## Handoff notes
- `make deploy ENV=homelab` runs `deploy/homelab.sh`: deploys HEAD (clean tree; its `ghcr.io/francoaccifonte/nilda:<sha>` must be published, i.e. the `master` CI `image` job approved). Reads `PORTAINER_URL`, `PORTAINER_API_KEY` and `HOMELAB_HOSTNAME` from `.env.deploy`.
- The script merges the two compose files and sends them to Portainer; secrets live in the stack env, generated on first create.
- Migrations run in the `migrate` service; `app` starts after it succeeds.
- App publishes port 8030; NPM proxy host `nilda.holasoyfranco.com` forwards to it.
- One-time: add ghcr.io with a `read:packages` token under Portainer → Registries.
