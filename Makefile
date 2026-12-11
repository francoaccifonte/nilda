SECRET_KEY ?= dev-insecure
DEBUG ?= true
ALLOWED_HOSTS ?= localhost,127.0.0.1
export SECRET_KEY DEBUG ALLOWED_HOSTS

.PHONY: setup fmt lint test run shell

setup:
	mise trust
	mise install
	uv sync --locked

fmt:
	uv run ruff format .
	uv run ruff check --fix .

lint:
	uv run ruff format --check .
	uv run ruff check .
	uv run mypy .

test:
	uv run pytest

run:
	GIT_SHA=$$(git rev-parse --short HEAD) uv run python manage.py runserver

shell:
	uv run python manage.py shell
