-include .env.deploy
export HOMELAB_HOSTNAME PORTAINER_URL PORTAINER_API_KEY

SECRET_KEY ?= dev-insecure
DEBUG ?= true
ALLOWED_HOSTS ?= localhost,127.0.0.1
DATABASE_URL ?= postgres://nilda@localhost:5432/nilda
export SECRET_KEY DEBUG ALLOWED_HOSTS DATABASE_URL

.PHONY: setup db fmt lint test run shell build push deploy

setup:
	git config core.hooksPath .githooks
	mise trust
	mise install
	uv sync --locked
	mise exec -- pnpm --dir web install --frozen-lockfile

db:
	test -d .pgdata || mise exec -- initdb -D .pgdata -U nilda --auth=trust
	mise exec -- pg_ctl -D .pgdata status >/dev/null || mise exec -- pg_ctl -D .pgdata -l .pgdata/server.log -o "-k $(CURDIR)/.pgdata" -w start
	mise exec -- psql -h localhost -U nilda -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='nilda'" | grep -q 1 || mise exec -- createdb -h localhost -U nilda nilda

fmt:
	uv run ruff format .
	uv run ruff check --fix .
	mise exec -- pnpm --dir web fmt

lint:
	uv run ruff format --check .
	uv run ruff check .
	uv run mypy .
	uv run tach check
	mise exec -- pnpm --dir web lint
	mise exec -- hadolint Dockerfile
	mise exec -- actionlint
	mise exec -- shellcheck deploy/*.sh .githooks/pre-push

test: db
	uv run pytest
	mise exec -- pnpm --dir web test

run: db
	mise exec -- pnpm --dir web build
	uv run python manage.py migrate --noinput
	GIT_SHA=$$(git rev-parse --short HEAD) uv run python manage.py runserver

shell: db
	uv run python manage.py shell

build:
	SHA=$$(git rev-parse --short HEAD); docker build --build-arg GIT_SHA=$$SHA -t nilda:$$SHA -t nilda:local .

push:
	test -n "$(IMAGE)"
	SHA=$$(git rev-parse --short HEAD); docker buildx build --platform linux/amd64,linux/arm64 --build-arg GIT_SHA=$$SHA -t $(IMAGE):$$SHA --push .

deploy:
	test -n "$(ENV)"
	deploy/$(ENV).sh
