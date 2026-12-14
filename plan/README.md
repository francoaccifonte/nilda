# Nilda — meal planning + nutrition

## Goal
Plan a household's meals for a period (default: one week, made on Sunday), generate the plan
automatically from the recipes the household knows and likes, turn it into a grocery list, log
what was actually eaten, and report macros against personal targets.

## Non-goals (until core is done, B0–B13)
- Micronutrients beyond the nutrient list below.
- AI-generated recipes, image recognition, native mobile apps.
- Pantry/stock inventory tracking, prices, supermarket integrations.

## Shared contracts

### Stack (pinned exactly; versions fixed in B0 lockfiles)
| Concern | Choice |
|---|---|
| Language / tools | Python 3.14, `uv` (deps + lockfile), `mise.toml` (tool versions) |
| Web | Django 5.2 LTS + Django Ninja JSON API under `/api/v1/`; React + TypeScript SPA (Vite) |
| Auth | `django-allauth` headless (email login, email verification, invites) |
| DB | PostgreSQL 18 |
| i18n | `react-i18next` + Django gettext; locales `en`, `es-AR` |
| Boundaries | `tach` (`tach check` in `make lint`) |
| Charts | Chart.js (vendored, pinned) |
| Logging | `structlog` JSON to stdout, `request_id` on every line (from `X-Request-ID` or generated) |
| Lint / test | Ruff (lint + format), mypy (strict on `domain/`), pytest + pytest-django; ESLint + Prettier + `tsc --noEmit` + Vitest; `terraform fmt/validate` + tflint; shellcheck; hadolint |
| Scheduler | `supercronic` sidecar running idempotent `manage.py` commands |
| Container | One image (`ghcr.io/<owner>/nilda:<git-sha>`), gunicorn (API + built SPA), non-root, multi-stage |
| CI | GitHub Actions: `make lint test`, build + push image on `master` |

### Deploy topology
- **Homelab**: `deploy/compose.yml` + `deploy/compose.homelab.yml` (app, postgres; Nginx Proxy Manager on the host terminates TLS).
  Deployed with `make deploy ENV=homelab` (Portainer stack via its API).
- **AWS (portfolio)**: Terraform in `infra/aws/`. One ARM EC2 (t4g.small) running the same compose
  file + `compose.aws.yml`; EBS gp3 for Postgres; Elastic IP; optional Route53 record (tfvar);
  Caddy TLS; SSM Session Manager only (no SSH); secrets in SSM Parameter Store; logs to CloudWatch
  (retention 30d); nightly `pg_dump` to S3 (lifecycle 30d); budget alert; 5xx/health alarms.
  Remote state in S3 (`<account id>-tfstate`, `use_lockfile = true`). Deployed with
  `make deploy ENV=aws` (SSM send-command: pull image, `compose up -d`, migrate).
- Same image, same migrations, config only via env vars (`DJANGO_SETTINGS_MODULE=nilda.settings`,
  `DATABASE_URL`, `SECRET_KEY`, `ALLOWED_HOSTS`, `EMAIL_URL`, `OFF_USER_AGENT`, `TIME_ZONE`).

### Make targets (single entry points; CI runs exactly these)
`make setup | fmt | lint | test | run | build | plan ENV= | apply ENV= | deploy ENV= | backup ENV= | restore ENV=`

### Folder layout
```
nilda/                 Django project (settings, urls, wsgi, logging)
apps/<context>/        one Django app per bounded context
  public/              the only module other apps may import: functions + DTOs
  domain/              pure Python: entities, value objects, rules (no Django imports)
  services.py          application services (use cases, transactions)
  models.py            persistence
  http.py              entry points: Ninja router → call one service → JSON
  tests/               mirrors source files
web/                   React SPA; design system in `web/src/components/` (tokens, shared components)
deploy/                compose files, Caddyfile, scheduler crontab
infra/aws/             Terraform
plan/                  this plan
```

### Bounded contexts (Django apps)
| App | Owns |
|---|---|
| `accounts` | User, Household (tenant), Membership, Invite, household settings, user language |
| `catalog` | Food, Nutrients, Portion, food sources (USDA, Open Food Facts, custom), Recipe, RecipeIngredient, tags, preference (rating, favorite, in rotation) |
| `journal` | MealEntry, MealItem (what a user ate), NutritionTarget, reports |
| `planning` | MealPlan, PlanSlot (incl. leftovers), generator, GroceryList, GroceryItem, pantry staples |

Calendar is a SPA page composing the `journal` and `planning` APIs (no app).

Apps call each other only through `apps.<app>.public`, never another app's services or models.
Allowed dependencies: `catalog → accounts`, `journal → catalog, accounts`, `planning → journal, catalog, accounts`.
Enforced by `tach.toml`.

### Glossary (ubiquitous language — use these names in code and UI)
- **Household**: the tenant. Owns recipes, plans, grocery lists. Has members (Users).
- **Food**: an ingredient or product with nutrients per 100 g. Source: `usda`, `off` (barcode), `custom`.
- **Portion**: a named household measure of a Food with its gram weight ("1 cup", "1 unit").
- **Quantity**: amount + unit, always convertible to grams for a given Food.
- **Recipe**: dish the household can cook. `status`: `placeholder` | `complete`. Yields N servings.
- **Meal type**: `breakfast` | `lunch` | `dinner` | `snack`.
- **Meal entry**: one meal a user ate on a date, with a meal type; contains **meal items** (Food or Recipe + quantity/servings).
- **Home made**: a meal entry flagged as cooked at home; produces/links a Recipe.
- **Meal plan**: plan for a household over a **period** (start date + length in days).
- **Slot**: (date, meal type) in a plan; holds a Recipe + servings, can be **locked**.
- **Leftovers**: a slot eating servings cooked in an earlier slot (`leftover_of`); the source slot cooks for both.
- **Generate / Shuffle / Swap**: create all slots / re-roll unlocked slots / replace one slot.
- **Grocery list**: aggregated ingredients for a plan, minus **pantry staples**, plus manual items.
- **Target**: per-user daily nutrient goal. **Report**: actual vs target over a date range.

### Data rules
- Tenancy: every household-owned row has `household_id`; every query goes through
  `Model.objects.for_household(h)`. Each slice adds a test proving cross-household isolation.
  Per-user rows (meal entries, targets) additionally filter by `user_id`.
- Nutrients stored per 100 g on Food: `kcal, protein_g, carbs_g, fat_g, fiber_g, sugar_g, sat_fat_g, sodium_mg`
  (nullable = unknown; reports show "incomplete" rather than treating unknown as 0).
- Quantities: canonical unit is grams. Units: `g, kg, ml, l, tsp, tbsp, cup, unit` + Food portions.
  Volume → grams uses Food density/portion; if not convertible the line is flagged, never guessed.
- Metric-first; dates in household time zone (default `America/Argentina/Buenos_Aires`).
- Money is out of scope.
- i18n: every UI string and email in `en` and `es-AR` from B0; user content (recipe/meal names) is not translated. No language prefix in URLs.

### Routes (SPA; data from the JSON API under `/api/v1/`)
`/healthz` · `/accounts/…` · `/foods/` · `/log/<date>/` · `/recipes/` · `/plans/` · `/plans/<id>/` ·
`/plans/<id>/groceries/` · `/reports/` · `/calendar/<yyyy>/<mm>/` · `/settings/`

### External data sources
- **USDA FoodData Central** (Foundation + SR Legacy, public domain): imported once into Postgres by
  `manage.py import_usda <zip>`; generic ingredients. Names are English; Spanish aliases editable.
- **Open Food Facts** (ODbL): barcode lookup via API, result cached as a `Food(source=off)`.
  ~14k Argentine products (Arcor, Ilolay, Terrabusi, …); misses fall back to manual entry from the label.
- **Custom**: user-entered foods (from the package label).

## Status
| Slice | Name | Status |
|---|---|---|
| B0A | Walking skeleton | done |
| B0B | Postgres | done |
| B0C | Structured logging | done |
| B0D | App boundaries | done |
| B0E | React SPA | done |
| B0F | i18n | done |
| B0G | Container image | done |
| B0H | CI | todo |
| B0I | Homelab environment | done |
| B0J | AWS environment | todo |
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
| B11A | AWS logs | todo |
| B11B | Health alarm | todo |
| B12 | Scheduled weekly planning | todo |
| B12A | Backups | todo |
| B12B | Budget alert | todo |
| B13 | Portfolio demo | todo |
