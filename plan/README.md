# Nilda — meal planning + nutrition

## Goal
Plan a household's meals for a period (default: one week, made on Sunday), generate the plan
automatically from the recipes the household knows and likes, including cooking once for two meals
(leftovers), turn it into a grocery list, log what was actually eaten, and report macros against
personal targets. Multi-language (English, Spanish) from the first slice.

## Non-goals (until core is done, B0–B13)
- Micronutrients beyond the nutrient list below.
- AI-generated recipes, image recognition, native mobile apps.
- Pantry/stock inventory, prices, supermarket integrations.
- Merging duplicate grocery items across sources (e.g. branded vs generic milk).

## Shared contracts

### Stack (pinned exactly; versions fixed in B0 lockfiles)
| Concern | Choice |
|---|---|
| Tool versions | `mise.toml` (Python 3.14, Node 24 LTS, pnpm, terraform, tflint) |
| Backend | Django 5.2 LTS, Django Ninja (JSON API + OpenAPI 3) under `/api/v1/`, `uv` lockfile |
| Auth | `django-allauth` headless (session cookie, CSRF, same origin), email verification, invites |
| Frontend | React 19 + TypeScript SPA, Vite, React Router, TanStack Query, `openapi-typescript` + `openapi-fetch` client generated from the backend schema |
| i18n | Backend: Django gettext (emails, API error messages). Frontend: `react-i18next`. Locales: `en`, `es-AR` |
| Charts | Recharts |
| DB | PostgreSQL 18 (`unaccent`, `pg_trgm`) |
| Boundaries | `tach` (`tach check` in `make lint`) |
| Logging | `structlog` JSON to stdout, `request_id` on every line (from `X-Request-ID` or generated) |
| Backend checks | Ruff (lint + format), mypy (strict on `domain/` and `public/`), pytest + pytest-django |
| Frontend checks | ESLint (incl. `eslint-plugin-i18next` no-literal-string), Prettier, `tsc --noEmit`, Vitest + Testing Library |
| E2E | Playwright smoke per slice (`make e2e ENV=…`) |
| Infra checks | `terraform fmt -check`, `terraform validate`, tflint, shellcheck, hadolint |
| Scheduler | `supercronic` sidecar running idempotent `manage.py` commands |
| Container | One image (`ghcr.io/<owner>/nilda:<git-sha>`): gunicorn serves `/api`, whitenoise serves the built SPA with `index.html` fallback |
| CI | GitHub Actions: `make lint test` on PRs; on `master` build + push image |

### Deploy topology
- **Homelab**: `deploy/compose.yml` + `deploy/compose.homelab.yml` (app, postgres, scheduler, caddy).
  `make deploy ENV=homelab` (Docker context over SSH).
- **AWS (portfolio)**: Terraform in `infra/aws/`. One ARM EC2 (t4g.small) running the same compose file
  + `compose.aws.yml`; EBS gp3 for Postgres; Elastic IP; optional Route53 record (tfvar); Caddy TLS;
  SSM Session Manager only (no SSH); secrets in SSM Parameter Store; logs to CloudWatch (30 d);
  nightly `pg_dump` to S3 (lifecycle 30 d); budget alert; health/5xx alarms. Remote state in S3
  (`<account id>-tfstate`, `use_lockfile = true`). `make deploy ENV=aws` = SSM send-command: pull, migrate, `compose up -d`.
- Config only via env vars: `DATABASE_URL`, `SECRET_KEY`, `ALLOWED_HOSTS`, `EMAIL_URL`, `OFF_USER_AGENT`.

### Make targets (single entry points; CI runs exactly these)
`make setup | fmt | lint | test | e2e ENV= | run | build | plan ENV= | apply ENV= | deploy ENV= | backup ENV= | restore ENV=`

### Bounded contexts (Django apps)
| App | Owns |
|---|---|
| `accounts` | User, Household (tenant), Membership, Invite, household settings, user language |
| `catalog` | Food (USDA, Open Food Facts, custom), localized food names, Portion, Recipe, RecipeIngredient, recipe preferences |
| `journal` | MealEntry, MealItem (what a user ate), NutritionProfile, NutritionTarget, nutrition reports |
| `planning` | MealPlan, PlanSlot (incl. leftovers), generator, GroceryList, GroceryItem, pantry staples, scheduled planning |

Calendar is a SPA page composing the `journal` and `planning` HTTP APIs; no backend app.

Allowed dependencies (acyclic, enforced by `tach.toml`):
`catalog → accounts`, `journal → catalog, accounts`, `planning → journal, catalog, accounts`.

### App layout and boundary rule
```
apps/<app>/
  public/          THE ONLY module other apps may import: functions + DTOs (frozen dataclasses).
                   No models, querysets or Django objects cross the boundary.
  domain/          pure Python: entities, value objects, rules (no Django imports)
  services.py      application services (use cases, transactions); private to the app
  models.py        persistence; private to the app
  http.py          Ninja router (SPA endpoints) → calls own services; private to the app
  tests/
web/               React SPA
  src/components/  design system (tokens, shared components + tests)
  src/pages/       pages compose components; data via hooks
  src/api/         generated client (do not edit)
  src/i18n/        en.json, es-AR.json
deploy/  infra/aws/  plan/
```
- Cross-app calls go only through `apps.<other>.public`. `tach check` fails the build otherwise.
- `public/` functions take and return DTOs and primitive ids; they call their own app's services.

### i18n rules
- No user-visible literal strings in frontend code (lint rule) or backend messages (gettext).
  Every slice ships `en` and `es-AR`; a test fails on missing keys in either catalog.
- Language per user (default from browser); dates/numbers formatted with `Intl` for that locale.
- User content (recipe names, meal names, custom foods) is never translated.
- Foods: `name` in source language + `FoodName(locale, name)`; display uses the user's locale, falls back
  to source. Search is accent-insensitive across all names. ~300 common USDA foods seeded with `es-AR` names.

### Glossary (ubiquitous language — same names in code, API and UI keys)
- **Household**: the tenant. Owns recipes, plans, grocery lists. Has members (Users).
- **Food**: ingredient or product with nutrients per 100 g. Source: `usda`, `off` (barcode), `custom`.
- **Portion**: a named measure of a Food with its gram weight ("1 cup", "1 unit").
- **Quantity**: amount + unit, convertible to grams for a given Food.
- **Recipe**: dish the household can cook. `status`: `placeholder` | `complete`. Yields N servings.
  `keeps_as_leftover`: whether it can be eaten in a later slot.
- **Meal type**: `breakfast` | `lunch` | `dinner` | `snack`.
- **Meal entry**: one meal a user ate on a date with a meal type; contains **meal items** (Food + quantity, or Recipe + servings).
- **Home made**: a meal entry flagged as cooked at home; produces/links a Recipe.
- **Meal plan**: plan for a household over a **period** (start date + length in days).
- **Slot**: (date, meal type) in a plan. Kind `cook` (recipe, servings cooked, servings eaten now) or
  `leftover` (points to its cook slot, servings eaten). Can be **locked**.
- **Batch**: a cook slot plus its leftover slots. Invariant: servings eaten across the batch ≤ servings cooked.
- **Generate / Shuffle / Swap**: fill empty slots / re-roll unlocked slots / replace one slot. A batch moves as a unit.
- **Grocery list**: ingredients of a plan's cook slots, minus **pantry staples**, plus manual items.
- **Target**: per-user daily nutrient goal. **Report**: actual vs target over a date range.

### Data rules
- Tenancy: household-owned rows have `household_id`; every query goes through `Model.objects.for_household(h)`.
  Per-user rows (meal entries, targets) also filter by `user_id`. Each slice adds a cross-household isolation test.
- Nutrients per 100 g: `kcal, protein_g, carbs_g, fat_g, fiber_g, sugar_g, sat_fat_g, sodium_mg`
  (null = unknown; reports show "incomplete", never treat unknown as 0).
- Quantities: canonical unit grams. Units `g, kg, ml, l, tsp, tbsp, cup, unit` + Food portions.
  Non-convertible quantities are flagged, never guessed.
- Metric; dates in household time zone (default `America/Argentina/Buenos_Aires`).

### HTTP API (`/api/v1/`, JSON, OpenAPI at `/api/v1/openapi.json`)
`/healthz` · `/api/v1/auth/…` (allauth headless) · `/households/…` · `/foods/…` · `/recipes/…` ·
`/journal/<date>/…` · `/targets/…` · `/reports/…` · `/plans/…` · `/plans/<id>/groceries/…`

### SPA routes
`/` · `/log/:date` · `/foods` · `/recipes` · `/recipes/:id` · `/plans` · `/plans/:id` ·
`/plans/:id/groceries` · `/reports` · `/calendar/:yyyy/:mm` · `/settings`

### External data sources
- **USDA FoodData Central** (Foundation + SR Legacy, public domain): imported by `manage.py import_usda <zip>`.
- **Open Food Facts** (ODbL): barcode lookup via API, cached as `Food(source=off)`. ~14k Argentine products;
  misses fall back to manual entry from the label.
- **Custom**: household-entered foods.

## Status
| Slice | Name | Status |
|---|---|---|
| B0 | Walking skeleton | todo |
| B1 | Accounts and households | todo |
| B2 | Food catalog (USDA + custom) | todo |
| B3 | Daily meal log | todo |
| B4 | Recipe manager + home made meals | todo |
| B5 | Meal plan (manual, with leftovers) | todo |
| B6 | Plan generation, shuffle, swap | todo |
| B7 | Grocery list | todo |
| B8 | Barcode lookup (Open Food Facts) | todo |
| B9 | Targets and nutrition reports | todo |
| B10 | Calendar | todo |
| B11 | Log from plan | todo |
| B12 | Scheduled weekly planning | todo |
| B13 | Portfolio demo | todo |
