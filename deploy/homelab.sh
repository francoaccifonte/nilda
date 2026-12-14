#!/usr/bin/env bash
# Deploy HEAD's CI-built image to the homelab host: copy compose files, migrate, start, smoke-check.
set -euo pipefail

host="${HOMELAB_SSH:?set HOMELAB_SSH in .env.deploy, e.g. user@192.168.1.200}"
hostname="${HOMELAB_HOSTNAME:?set HOMELAB_HOSTNAME in .env.deploy, e.g. nilda.example.com}"
if [[ -n "$(git status --porcelain)" ]]; then
  echo "Commit your changes first: deploys are tagged with the git sha" >&2
  exit 1
fi
sha="$(git rev-parse --short HEAD)"
remote_dir="nilda" # relative to the SSH user's home

echo "==> Copying compose files to ${host}"
ssh "${host}" mkdir -p -- "${remote_dir}"
scp -q deploy/compose.yml deploy/compose.homelab.yml "${host}:${remote_dir}/"

echo "==> Pulling, migrating and starting ${sha}"
ssh "${host}" bash -s -- "${remote_dir}" "${sha}" "${hostname}" <<'REMOTE'
set -euo pipefail
cd "$1"
export NILDA_SHA="$2"
# First deploy only: generate secrets into a host-only .env.
if [[ ! -f .env ]]; then
  umask 077
  {
    echo "SECRET_KEY=$(head -c 48 /dev/urandom | base64 | tr -dc 'A-Za-z0-9')"
    echo "POSTGRES_PASSWORD=$(head -c 32 /dev/urandom | base64 | tr -dc 'A-Za-z0-9')"
    echo "ALLOWED_HOSTS=$3,localhost"
  } > .env
fi
compose=(docker compose -f compose.yml -f compose.homelab.yml)
"${compose[@]}" pull app
"${compose[@]}" run --rm -T app python manage.py migrate --noinput </dev/null # keep stdin (this script) unread
"${compose[@]}" up -d --wait --remove-orphans
REMOTE

echo "==> Smoke check https://${hostname}/healthz"
response="$(curl -fsS --retry 5 --retry-delay 3 --retry-all-errors "https://${hostname}/healthz")"
echo "${response}"
[[ "${response}" == *"\"version\": \"${sha}\""* ]] || { echo "Unexpected version" >&2; exit 1; }
