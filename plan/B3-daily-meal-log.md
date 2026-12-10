# B3 — Daily meal log

## Scope
- `journal`: `MealEntry` (user, date, meal type, optional name, home_made flag), `MealItem` (food + quantity).
  Nutrition computed through `catalog.public`.
- SPA `/log/:date`: breakfast, lunch, dinner, snacks (multiple snack entries).
- Add item: food typeahead, quantity + unit/portion; edit and delete items.
- Day and per-meal totals (kcal, protein, carbs, fat); "incomplete" marker for unknown nutrients or
  non-convertible quantities.
- Previous/next day; default = today in household time zone.

## Acceptance criteria
- Logging "2 eggs", "200 g rice + 150 g chicken" and two snacks gives totals matching hand-computed USDA values (test).
- Another household member does not see this user's log.
- Totals update immediately after adding/removing an item (optimistic update, reconciled with server).
- Usable at 360 px width; fully usable in both languages.

## Handoff notes
