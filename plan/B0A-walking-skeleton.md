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
