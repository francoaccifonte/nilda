# B0E — React SPA

## Scope
- React SPA (Vite, TypeScript) in `web/`, `web/pnpm-lock.yaml` committed; built SPA served by Django.
- ESLint + Prettier + `tsc --noEmit` + Vitest in `make lint` / `make test`.
- Base page rendered through the design system (`web/src/components/`: tokens, base layout).

## Acceptance criteria
- `/` renders the home page through the base layout.
- `make setup lint test` passes on a clean clone.

## Handoff notes
- `web/`: pnpm (exact pins, `packageManager` set), Vite 8, React 19, Tailwind 4 (`@tailwindcss/vite`), TypeScript 6.0 (typescript-eslint caps `<6.1`). `pnpm-workspace.yaml` holds pnpm's release-age exclusions.
- Design system: tokens in `web/src/components/tokens.css` (`@theme`); components use Tailwind utilities only. `BaseLayout` wraps every page; `App.tsx` renders `HomePage` inside it. No router yet.
- Vite `base` is `/static/`; `web/dist` is exposed through `STATICFILES_DIRS` and served by WhiteNoise (`WHITENOISE_USE_FINDERS = True`, no `collectstatic`). B0G must run `pnpm --dir web build` in the image build.
- `nilda/spa.py` serves `web/dist/index.html` (`settings.SPA_INDEX`) for every GET not starting with `api/`; the catch-all is last in `nilda/urls.py`, so new Django routes go above it.
- Every `make` target covers both stacks. `make run` builds the SPA first. Tests that need the SPA index use a temp file; `web/dist` is not required for `make test`.
- `make db` fails if another Postgres already holds port 5432.
