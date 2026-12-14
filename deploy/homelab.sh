#!/usr/bin/env bash
# Deploy HEAD's CI-built image to the homelab: create or update the Portainer stack, smoke-check.
set -euo pipefail

url="${PORTAINER_URL:?set PORTAINER_URL in .env.deploy, e.g. https://192.168.1.200:9443}"
key="${PORTAINER_API_KEY:?set PORTAINER_API_KEY in .env.deploy}"
hostname="${HOMELAB_HOSTNAME:?set HOMELAB_HOSTNAME in .env.deploy, e.g. nilda.example.com}"
if [[ -n "$(git status --porcelain)" ]]; then
  echo "Commit your changes first: deploys are tagged with the git sha" >&2
  exit 1
fi
sha="$(git rev-parse --short HEAD)"
stack="nilda"
endpoint="3" # Portainer's local Docker environment

# Portainer has a self-signed cert. The key goes through a config fd to stay out of the process list.
api() {
  curl --silent --show-error --fail-with-body --insecure \
    --config <(printf 'header = "X-API-Key: %s"\n' "${key}") "$@"
}
jq() {
  mise exec -- jq "$@"
}
random() {
  head -c 48 /dev/urandom | base64 | tr -dc 'A-Za-z0-9'
}

# Portainer takes a single file; --no-interpolate keeps ${VAR} for the stack env.
file="$(docker compose --project-name "${stack}" -f deploy/compose.yml -f deploy/compose.homelab.yml config --no-interpolate)"
existing="$(api "${url}/api/stacks" | jq --compact-output --arg name "${stack}" 'map(select(.Name == $name))[0] // empty')"

if [[ -z "${existing}" ]]; then
  echo "==> Creating stack ${stack} at ${sha}"
  # Secrets are generated once and then live only in the stack env.
  env="$(SECRET_KEY="$(random)" POSTGRES_PASSWORD="$(random)" \
    ALLOWED_HOSTS="${hostname},localhost" NILDA_SHA="${sha}" jq --null-input \
    '["SECRET_KEY", "POSTGRES_PASSWORD", "ALLOWED_HOSTS", "NILDA_SHA"] | map({name: ., value: env[.]})')"
  method="POST"
  path="stacks/create/standalone/string?endpointId=${endpoint}"
else
  echo "==> Updating stack ${stack} to ${sha}"
  env="$(jq --arg sha "${sha}" '.Env | map(if .name == "NILDA_SHA" then .value = $sha else . end)' <<<"${existing}")"
  method="PUT"
  path="stacks/$(jq '.Id' <<<"${existing}")?endpointId=$(jq '.EndpointId' <<<"${existing}")"
fi

# The env reaches jq and curl on stdin, never as arguments.
# A successful response echoes the stack env, secrets included, so the body is printed only on failure.
result="$(jq --arg name "${stack}" --arg file "${file}" \
  '{name: $name, stackFileContent: $file, env: ., prune: true, pullImage: false}' <<<"${env}" |
  api --request "${method}" --header 'Content-Type: application/json' --data @- "${url}/api/${path}")" ||
  { printf '%s\n' "${result}" >&2; exit 1; }

echo "==> Smoke check https://${hostname}/healthz"
response="$(curl -fsS --retry 10 --retry-delay 3 --retry-all-errors "https://${hostname}/healthz")"
echo "${response}"
[[ "${response}" == *"\"version\": \"${sha}\""* ]] || { echo "Unexpected version" >&2; exit 1; }
