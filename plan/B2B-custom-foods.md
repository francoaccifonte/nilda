# B2B — Custom foods

## Scope
- Create and edit a custom food (from a package label): name and the README nutrients, all optional; one
  "values are per ___ g" field (default 100), stored converted to per 100 g.
- Custom foods belong to the active household (`household_id`, `source=custom`); any member can edit them.
  Curated foods are read-only. No delete.
- Custom foods appear in `/foods/` search and detail for their household only.

## Acceptance criteria
- A custom food entered as "per 30 g" with 120 kcal displays 400 kcal per 100 g.
- A food saved with only a name is accepted and shows its nutrients as unknown.
- Another household neither finds nor edits it (cross-household isolation test); curated foods reject edits.

## Handoff notes
- API: `POST /api/v1/foods` and `PATCH /api/v1/foods/{id}` take a label `{name, grams = 100, <nutrients>}`; the
  values are stored per 100 g (`catalog/domain/food_label.py`). A PATCH replaces every value: a nutrient left out
  becomes unknown. Curated food → 403, another household's food → 404, no active household → 403.
- `Food.objects.visible_to(household)`: curated foods plus the household's custom foods; search and detail use it.
- SPA: `foods/FoodForm` (shared by `/foods/new/` and `/foods/:id/edit/`, opens the food once saved),
  `foods/useFood` (loads a food; also used by `FoodPage`). "Edit" shows on custom foods only.
- `renderWithAuth` renders any unlisted route as "at <path>", for tests that navigate.
