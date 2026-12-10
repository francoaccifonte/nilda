# B2 — Food catalog (USDA + custom)

## Scope
- `catalog`: `Food`, `FoodName(locale, name)`, `Portion`; nutrients per README; `source` (`usda` | `off` | `custom`);
  `household_id` null for global foods, set for custom foods.
- `manage.py import_usda <zip>`: idempotent import of FDC Foundation + SR Legacy (nutrients + portions).
- Seed `es-AR` names for ~300 common USDA foods (fixture reviewed by the user).
- Search (`/api/v1/foods?q=`, SPA `/foods`): `unaccent` + trigram over all names; results show the name in the
  user's locale with fallback to source name.
- Food detail: nutrients per 100 g and per portion.
- Create/edit custom food from a label (per 100 g or per serving input, stored per 100 g).
- Add a localized name to any food (household-scoped).
- Domain: `Quantity` value object, conversion to grams for all units and portions; non-convertible → explicit error.
- `catalog.public`: `get_foods(ids)` (nutrients DTO), `to_grams(food_id, quantity)`, `search_foods(q, locale)`.

## Acceptance criteria
- With language `es-AR`, searching "pechuga" or "azucar" returns the USDA chicken breast / sugar with Spanish names;
  with `en`, "chicken breast" returns the same food in English. < 300 ms on the AWS host.
- Food detail shows kcal/protein/carbs/fat per 100 g and per "1 cup" where USDA has that portion.
- A custom food entered "per 30 g serving" shows correct per-100 g values.
- Re-running the import does not duplicate foods.
- Quantity conversion has unit tests for every unit, including the non-convertible case.

## Handoff notes
