# Nilda — meal planning + nutrition

## Goal
Plan a household's meals ahead (proposed weekly, default on Sunday), generate the plan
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
| Auth | Django auth: email + password, session cookie; no email sending |
| DB | PostgreSQL 18 |
| i18n | `react-i18next`; locales `en`, `es-AR` |
| Boundaries | `tach` (`tach check` in `make lint`) |
| Charts | Chart.js (vendored, pinned) |
| Logging | `structlog` JSON to stdout, `request_id` on every line (from `X-Request-ID` or generated) |
| Lint / test | Ruff (lint + format), mypy (strict on `domain/`), pytest + pytest-django; ESLint + Prettier + `tsc --noEmit` + Vitest; shellcheck; hadolint |
| Scheduler | `supercronic` sidecar running idempotent `manage.py` commands |
| Container | One image (`ghcr.io/<owner>/nilda:<git-sha>`), gunicorn (API + built SPA), non-root, multi-stage |
| CI | GitHub Actions: `make lint test`, build + push image on `master` |

### Deploy topology
- **Homelab**: `deploy/compose.yml` + `deploy/compose.homelab.yml` (app, postgres; Nginx Proxy Manager on the host terminates TLS).
  Deployed with `make deploy ENV=homelab` (Portainer stack via its API).
- Same image, same migrations, config only via env vars (`DJANGO_SETTINGS_MODULE=nilda.settings`,
  `DATABASE_URL`, `SECRET_KEY`, `ALLOWED_HOSTS`, `OFF_USER_AGENT`, `TIME_ZONE`).

### Make targets (single entry points; CI runs exactly these)
`make setup | fmt | lint | test | run | build | deploy ENV=`

### Folder layout
```
nilda/                 Django project (settings, urls, wsgi, logging)
apps/<context>/        one Django app per bounded context
  public/              the only module other apps may import: functions + DTOs
  domain/              pure Python: entities, value objects, rules (no Django imports)
  services.py          application services (use cases, transactions)
  models/              persistence, one model per file
  http.py              entry points: Ninja router → call one service → JSON
  tests/               mirrors source files
web/                   React SPA; design system in `web/src/components/` (tokens, shared components)
deploy/                compose files, scheduler crontab
plan/                  this plan
```

### Bounded contexts (Django apps)
| App | Owns |
|---|---|
| `accounts` | User, Household (tenant), Membership, Invite, household settings, user language |
| `catalog` | Food, Nutrients, Portion, food sources (USDA, Open Food Facts, custom), Recipe, RecipeIngredient, tags, preference (rating, favorite, in rotation) |
| `journal` | LogItem (what a user ate), NutritionTarget, reports |
| `planning` | PlannedMeal (incl. leftovers), generator, GenerationRun, GroceryList, GroceryItem, pantry staples |

Calendar is a SPA page composing the `journal` and `planning` APIs (no app).

Apps call each other only through `apps.<app>.public`, never another app's services or models.
Allowed dependencies: `catalog → accounts`, `journal → catalog, accounts`, `planning → journal, catalog, accounts`.
Enforced by `tach.toml`.

### Glossary (ubiquitous language — use these names in code and UI)
- **Household**: the tenant. Owns recipes, planned meals, grocery lists. Has members (Users).
- **Membership**: a user's place in a household, with a role (`owner` | `member`). A user can have several.
- **Active household**: the membership in use, picked in the session when a user has several.
- **Invite**: a single-use link, valid 7 days, that makes whoever opens it a member.
- **Food**: an ingredient or product with nutrients per 100 g. Source: `usda`, `off` (barcode), `custom`.
- **Portion**: a named measure of a Food with its gram weight (from USDA: "1 large", "1 cup").
- **Quantity**: amount + unit (`g`, `kg` or a portion of the line's Food), always convertible to grams.
- **Recipe**: dish the household can cook. Yields N servings (one person's portion each; fractions allowed).
  **Incomplete** when it has no ingredients or an ingredient's food has an unknown macro.
- **Meal type**: `breakfast` | `lunch` | `dinner` | `snack`.
- **Log line** (`LogItem`): one thing a user ate on a date, with a meal type and optional time (`ate_at`): Food + quantity, or Recipe + servings.
- **Home made**: a Recipe created from the day log, while logging what was cooked at home.
- **Slot**: a (date, meal type) of the household. Empty, or holding one planned meal.
- **Planned meal** (`PlannedMeal`): what the household will eat in a slot, for `people` people: a Recipe (1 serving
  each), a Food + amount per person, or only a note. There is no plan entity: planned meals form one timeline.
- **Planning view**: `/plan/` over any date range. **Current window**: from the most recent plan start weekday, for the
  default length; the dashboard proposes planning it while it has empty slots.
- **Leftovers**: a planned meal eating servings cooked in an earlier one (`leftover_of`); the source cooks for both.
- **Origin**: `manual` (entered by hand) or `generated`.
- **Generate / Shuffle / Swap**: fill empty slots / re-roll generated meals / replace one meal, over a date range.
- **Grocery list**: aggregated ingredients for a date range, minus **pantry staples**, plus manual items.
- **Target**: per-user daily nutrient goal. **Report**: actual vs target over a date range.

### Data rules
- Tenancy: every household-owned row has `household_id`; every query goes through
  `Model.objects.for_household(h)`. Each slice adds a test proving cross-household isolation.
  Per-user rows (log lines, targets) additionally filter by `user_id`.
- Nutrients stored per 100 g on Food: `kcal, protein_g, carbs_g, fat_g, fiber_g, sugar_g, sat_fat_g, sodium_mg`
  (nullable = unknown; reports show "incomplete" rather than treating unknown as 0).
- Quantities: canonical unit is grams. Units: `g, kg` + Food portions. No volume units.
- Metric-first; dates in household time zone (default `America/Argentina/Buenos_Aires`).
- Money is out of scope.
- i18n: every UI string in `en` and `es-AR` from B0; user content (recipe/meal names), food names (Spanish only) and error messages (English only) are not translated. No language prefix in URLs.

### Routes (SPA; data from the JSON API under `/api/v1/`)
`/healthz` · `/accounts/…` · `/foods/` · `/log/<date>/` · `/recipes/` · `/plan/?from=&to=` ·
`/groceries/?from=&to=` · `/reports/` · `/calendar/<yyyy>/<mm>/` · `/settings/` · `/households/`

### External data sources
- **USDA FoodData Central** (SR Legacy, public domain): a curated seed file of everyday ingredients with Spanish
  names, loaded by `manage.py load_foods` on every deploy; nutrients copied from USDA, no runtime calls.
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
| B1A | Auth API | done |
| B1B | Auth UI | done |
| B1C | Invites | done |
| B1D | User language | done |
| B1E | Household name and time zone | done |
| B1F | Plan defaults | done |
| B2A | Food catalog (curated USDA foods) | done |
| B2B | Custom foods | done |
| B3A | Daily meal log (grams) | done |
| B3B | Portions | done |
| B4A | Recipe book | done |
| B4B | Home made in the log | done |
| B5A | Planned meals and the planning view | todo |
| B5B | Leftovers and the day summary | todo |
| B6 | Plan generation, shuffle, swap | todo |
| B7 | Grocery list | todo |
| B8 | Barcode lookup (Open Food Facts) | todo |
| B9 | Targets and nutrition reports | todo |
| B10 | Calendar | todo |
| B11 | Log from plan | todo |
| B12 | Scheduled weekly planning | todo |
| B13 | Portfolio demo | todo |
