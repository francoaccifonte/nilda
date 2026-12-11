# B0E — React SPA

## Scope
- React SPA (Vite, TypeScript) in `web/`, `web/pnpm-lock.yaml` committed; built SPA served by Django.
- ESLint + Prettier + `tsc --noEmit` + Vitest in `make lint` / `make test`.
- Base page rendered through the design system (`web/src/components/`: tokens, base layout).

## Acceptance criteria
- `/` renders the home page through the base layout.
- `make setup lint test` passes on a clean clone.

## Handoff notes
