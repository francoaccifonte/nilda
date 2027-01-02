# Linked worktrees share the main one's .env.deploy and Postgres cluster, each with its own database.
GIT_COMMON := $(shell git rev-parse --path-format=absolute --git-common-dir)
GIT_WORKTREE := $(shell git rev-parse --absolute-git-dir)
MAIN := $(patsubst %/.git,%,$(GIT_COMMON))
DB_NAME := nilda
DB_CREATE := createdb -h localhost -U nilda $(DB_NAME)
ifneq ($(GIT_WORKTREE),$(GIT_COMMON))
DB_NAME := nilda_$(shell basename "$(GIT_WORKTREE)" | tr 'A-Z' 'a-z' | tr -c 'a-z0-9\n' _)
DB_CREATE := uv run python -m devtools clone
endif
PGDATA := $(MAIN)/.pgdata
PORT ?= 8000
CHECKED = $$(git ls-files -co --exclude-standard '*.py' 'web/src/*.ts' 'web/src/*.tsx')

-include $(MAIN)/.env.deploy
export HOMELAB_HOSTNAME PORTAINER_URL PORTAINER_API_KEY

SECRET_KEY ?= dev-insecure
DEBUG ?= true
ALLOWED_HOSTS ?= localhost,127.0.0.1
DATABASE_URL ?= postgres://nilda@localhost:5432/$(DB_NAME)
SESSION_COOKIE_NAME ?= sessionid_$(DB_NAME)
export SECRET_KEY DEBUG ALLOWED_HOSTS DATABASE_URL SESSION_COOKIE_NAME

.PHONY: setup db db-reset db-promote prune replay fmt lint test run shell build smoke push deploy

setup:
	git config core.hooksPath .githooks
	mise trust
	mise install
	uv sync --locked
	mise exec -- pnpm --dir web install --frozen-lockfile

db:
	test -d $(PGDATA) || mise exec -- initdb -D $(PGDATA) -U nilda --auth=trust
	mise exec -- pg_ctl -D $(PGDATA) status >/dev/null || mise exec -- pg_ctl -D $(PGDATA) -l $(PGDATA)/server.log -o "-k $(PGDATA)" -w start
	mise exec -- psql -h localhost -U nilda -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='$(DB_NAME)'" | grep -q 1 || mise exec -- $(DB_CREATE)

db-reset:
	mise exec -- uv run python -m devtools reset

db-promote:
	mise exec -- uv run python -m devtools promote

prune:
	mise exec -- uv run python -m devtools prune $(if $(V),--verbose)

replay:
	uv run python -m devtools replay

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
	mise exec -- shellcheck deploy/*.sh scripts/*.sh .githooks/pre-push
	scripts/check-file-length.sh
	uv run python -m devtools.checks.mirrored_tests $(CHECKED)

test: db
ifeq ($(T),)
	uv run pytest
	mise exec -- pnpm --dir web test
else ifneq ($(filter web/%,$(T)),)
	mise exec -- pnpm --dir web test $(T:web/%=%)
else
	uv run pytest $(T)
endif

run: db
	mise exec -- pnpm --dir web build
	uv run python manage.py migrate --noinput
	uv run python manage.py load_foods
	mise exec -- pg_dump --schema-only --no-owner --no-privileges --restrict-key=nilda $(DATABASE_URL) > db/schema.sql
	GIT_SHA=$$(git rev-parse --short HEAD) uv run python manage.py runserver $(PORT)

shell: db
	uv run python manage.py shell

build:
	SHA=$$(git rev-parse --short HEAD); docker build --build-arg GIT_SHA=$$SHA -t nilda:$$SHA -t nilda:local .

smoke: build
	docker run --rm -e SECRET_KEY=smoke -e DATABASE_URL=postgres://smoke@localhost/smoke nilda:local python manage.py check

push:
	test -n "$(IMAGE)"
	SHA=$$(git rev-parse --short HEAD); docker buildx build --platform linux/amd64,linux/arm64 --build-arg GIT_SHA=$$SHA -t $(IMAGE):$$SHA --push .

deploy:
	test -n "$(ENV)"
	deploy/$(ENV).sh
