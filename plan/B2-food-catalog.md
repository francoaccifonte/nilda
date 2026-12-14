# B2 — Food catalog (USDA + custom)

## Scope
- `Food`, `Portion` models; nutrient fields per README contract; `source` (`usda` | `off` | `custom`);
  `household_id` null for global (USDA/OFF) foods, set for custom foods.
- `manage.py import_usda <zip>`: idempotent import of FDC Foundation + SR Legacy (nutrients + portions).
  Run as part of deploy on an empty catalog.
- Search page `/foods/`: Postgres full-text + trigram on name and aliases (English and Spanish aliases).
- Food detail: nutrients per 100 g and per portion.
- Create/edit custom food (from a package label: per-100 g or per-serving input, converted to per 100 g).
- Spanish alias editing on any food (household-scoped alias).
- Food names shown in the user's language (alias for that locale, fallback to source name).
- `catalog.public`: food nutrients, quantity → grams, food search.
- Domain: `Quantity` value object and conversion to grams (`g, kg, ml, l, tsp, tbsp, cup, unit`, portions);
  non-convertible → explicit error.

## Acceptance criteria
- Searching "chicken breast" or a saved alias "pechuga" returns the USDA food in < 300 ms on the homelab host.
- Food detail shows kcal/protein/carbs/fat per 100 g and per "1 cup" where USDA has that portion.
- A custom food entered as "per 30 g serving" displays correct per-100 g values.
- Re-running the import does not duplicate foods.
- Quantity conversion has unit tests for every unit, including the non-convertible case.

## Handoff notes
