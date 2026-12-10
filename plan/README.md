# Nilda — meal planning + nutrition

## Goal
Plan a household's meals for a period (default: one week, made on Sunday), generate the plan
automatically from the recipes the household knows and likes, turn it into a grocery list, log
what was actually eaten, and report macros against personal targets.

## Non-goals (until core is done, B0–B13)
- Micronutrients beyond the nutrient list below.
- AI-generated recipes, image recognition, native mobile apps.
- Pantry/stock inventory tracking, prices, supermarket integrations.
- Leftover modeling (cook once, eat twice) — backlog.

## Shared contracts

### Stack (pinned exactly; versions fixed in B0 lockfiles)
| Concern | Choice |
|---|---|
| Language / tools | Python 3.14, `uv` (deps + lockfile), `mise.toml` (tool versions) |
| Web | Django 5.2 LTS, server-rendered templates + HTMX 2, `django-cotton` components |
| Auth | `django-allauth` (email login, email verification, invites) |
| DB | PostgreSQL 18 |
| Charts | Chart.js (vendored, pinned) |
| Logging | `structlog` JSON to stdout, `request_id` on every line (from `X-Request-ID` or generated) |
| Lint / test | Ruff (lint + format), mypy (strict on `domain/`), pytest + pytest-django; `terraform fmt/validate` + tflint; shellcheck; hadolint |
| Scheduler | `supercronic` sidecar running idempotent `manage.py` commands |
| Container | One image (`ghcr.io/<owner>/nilda:<git-sha>`), gunicorn, non-root, multi-stage |
| CI | GitHub Actions: `make lint test`, build + push image on `master` |

### Deploy topology
- **Homelab**: `deploy/compose.yml` + `deploy/compose.homelab.yml` (app, postgres, scheduler, caddy).
  Deployed with `make deploy ENV=homelab` (Docker context over SSH).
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
  domain/              pure Python: entities, value objects, rules (no Django imports)
  services.py          application services (use cases, transactions)
  models.py            persistence
  views.py / urls.py   entry points: parse → call one service → render
  templates/<context>/
  tests/               mirrors source files
ui/                    design system: cotton components, CSS tokens, static
deploy/                compose files, Caddyfile, scheduler crontab
infra/aws/             Terraform
plan/                  this plan
```

### Bounded contexts (Django apps)
| App | Owns |
|---|---|
| `accounts` | User, Household (tenant), Membership, Invite, household settings |
| `foods` | Food, Nutrients, Portion, food sources (USDA, Open Food Facts, custom) |
| `recipes` | Recipe, RecipeIngredient, tags, preference (rating, favorite, in rotation) |
| `journal` | MealEntry, MealItem (what a user ate) |
| `nutrition` | NutritionTarget, reports |
| `planner` | MealPlan, PlanSlot, generator |
| `groceries` | GroceryList, GroceryItem, pantry staples |
| `calendar` | Read-only views composing journal + planner (no models) |

Contexts call each other only through `services.py` functions, never another app's models directly.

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

### Routes (HTML; HTMX partials share the same paths with `HX-Request`)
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
| B0 | Walking skeleton | todo |
| B1 | Accounts and households | todo |
| B2 | Food catalog (USDA + custom) | todo |
| B3 | Daily meal log | todo |
| B4 | Recipe manager + home made meals | todo |
| B5 | Meal plan (manual) | todo |
| B6 | Plan generation, shuffle, swap | todo |
| B7 | Grocery list | todo |
| B8 | Barcode lookup (Open Food Facts) | todo |
| B9 | Targets and nutrition reports | todo |
| B10 | Calendar | todo |
| B11 | Log from plan | todo |
| B12 | Scheduled weekly planning | todo |
| B13 | Portfolio demo and es-AR | todo |
