# B3A — Daily meal log (grams)

## Scope
- `journal` app: `LogItem` (user, household, date, meal type, optional `ate_at` time of day, food, amount in grams).
  Validation checks data integrity only: amount finite and > 0, meal type enum, food visible to the household.
  No limits on how many lines a meal has.
- Scoped by `for_household(h)` plus `user_id`; another user's line (same household included) returns 404.
- `catalog.public`: `search_foods(household, q)` (reuses the existing use case) and
  `nutrients_of(household, food_ids) → {id: NutrientsDTO}` (one query per day).
- API: `GET /api/v1/log/{date}`; `POST /api/v1/log/{date}/items`; `PATCH`/`DELETE /api/v1/log/items/{id}`.
  Every mutation returns the full day: lines grouped by meal type, per-meal and day totals, incomplete flags.
- Totals for kcal, protein, carbs, fat, per meal type and per day, computed at read time. Sums count known values
  only; "incomplete" on the line, meal and day when any nutrient is unknown. Never show unknown as 0.
- `/auth/me` membership gains `time_zone`. SPA `/log/` resolves today in that zone (`Intl`) and replaces the URL
  with `/log/<date>/`. Any date allowed, future included.
- `/log/<date>/`: sections breakfast, lunch, dinner, snack. Lines sorted by `ate_at` (lines without it last).
  Inline edit of food, grams and `ate_at`; delete without confirmation. Prev/next arrows and a "Today" link.
- Design system: `FoodCombobox` typeahead (calls `GET /foods?q=`, 250 ms debounce, from 2 characters).
- `apiFetch` gains DELETE.

## Acceptance criteria
- User logs "200 g rice + 150 g chicken" at lunch and two snack lines; totals match hand-computed values from
  USDA data (test with fixtures).
- A food with an unknown nutrient shows "incomplete" on its line, its meal and the day.
- Another member of the same household does not see this user's log; another household neither.
- Totals update without full page reload after adding/editing/removing a line.
- Usable on a phone viewport (360 px) without horizontal scroll (each line wraps: name, then grams + kcal).

## Handoff notes
