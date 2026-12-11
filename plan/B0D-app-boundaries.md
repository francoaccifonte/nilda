# B0D — App boundaries

## Scope
- `accounts` app stub with `public/`.
- `tach.toml` declaring apps, allowed dependencies and `public/` interfaces; `tach check` in `make lint`.

## Acceptance criteria
- An import of another app's non-`public` module makes `make lint` fail.

## Handoff notes
