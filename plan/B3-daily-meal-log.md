# B3 — Daily meal log

## Scope
- `MealEntry` (user, date, meal type, optional name, home_made flag), `MealItem` (food + quantity).
- `/log/<date>/`: sections breakfast, lunch, dinner, snacks (multiple snack entries allowed).
- Add item: search food (typeahead), quantity + unit/portion; edit and delete items.
- Food nutrients read via `catalog.public`.
- Day totals and per-meal totals for kcal, protein, carbs, fat; "incomplete" marker when any nutrient is unknown
  or a quantity could not be converted.
- Previous/next day navigation; default page = today in household time zone.

## Acceptance criteria
- User logs "2 eggs" at breakfast, "200 g rice + 150 g chicken" at lunch, and two snacks; totals match
  hand-computed values from USDA data (test with fixtures).
- Another member of the same household does not see this user's log.
- Totals update without full page reload after adding/removing an item.
- Usable on a phone viewport (360 px) without horizontal scroll.

## Handoff notes
