# B0D — App boundaries

## Scope
- `accounts` app stub with `public/`.
- `tach.toml` declaring apps, allowed dependencies and `public/` interfaces; `tach check` in `make lint`.

## Acceptance criteria
- An import of another app's non-`public` module makes `make lint` fail.

## Handoff notes
- `tach.toml` lists `nilda` (composition root) and `apps.accounts` as modules; `tach check` runs in `make lint`. Tests are excluded from checking.
- New app: add a `[[modules]]` block with its allowed `depends_on` (per `plan/README.md`) and add it to the `from` list of the `[[interfaces]]` block (only `public` is exposed).
- `nilda` may import `apps.<app>.public` only. B1A must hand the Ninja router to `nilda/urls.py` through `public` or expose `http` in the interface.
- `nilda/tests/test_boundaries.py` runs `tach check` against a temp project using the real `tach.toml`.
