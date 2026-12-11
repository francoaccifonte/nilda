# B0A — Walking skeleton

## Scope
- Repo layout per `plan/README.md`; `mise.toml`, `pyproject.toml`, `uv.lock` committed.
- Django project, settings from env, `/healthz` returns JSON with git sha (no DB check yet).
- Ruff (lint + format), mypy, pytest.
- Makefile: `setup`, `fmt`, `lint`, `test`, `run`.
- Project runs locally withouth docker.

## Acceptance criteria
- `make setup lint test` passes on a clean clone.
- After `make run`, `/healthz` returns `{"status":"ok","version":"<sha>"}`.

## Handoff notes
- `GIT_SHA` env var feeds `/healthz` `version` (default `unknown`); `make run` sets it from git. The image build (B0G) must set it.
- `DATABASES = {}` in `nilda/settings.py`; B0B adds it from `DATABASE_URL`.
- `SECRET_KEY` is required; the Makefile exports dev defaults for `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`.
