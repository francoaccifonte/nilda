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
- `journal.LogItem` (one model file): user, household, date, `meal_type` (`accounts.public` `MealType`), nullable
  `ate_at`, food (FK to `catalog.Food`), `amount` in grams. DB checks: amount finite and > 0, meal type in the enum.
  Read rows only through `LogItem.objects.owned_by(household, user_id)` (`for_household` + `user_id`).
- `catalog.public.foods`: `search_foods(household, q) -> list[FoodDTO]` and
  `nutrients_of(household, food_ids) -> {id: NutrientsDTO}` (one query; foods the household can't see are left out,
  which is also how journal checks that a food is visible). `NutrientsDTO` extends `FoodDTO(id, name)` with the
  eight nutrients per 100 g. journal imports only `catalog.public`.
- Domain (pure): `journal/domain/macros.py` (`MACROS` = kcal, protein_g, carbs_g, fat_g; `eaten(per_100_g, grams)`,
  `total(parts)`: sums of known values, None when no part knows it, `incomplete` if any part is), `domain/day.py`
  (`Line`, `Meal`, `Day`, `day_of(date, lines)`: all four meal types in enum order, lines by `ate_at`, untimed last,
  then id), `domain/amount.py` (`amount_error(grams)`). B3B converts portions to grams before these.
- Use cases: `DayLog`, `AddLogItem`, `UpdateLogItem` (`changes: LogItemChanges`, any of food_id, amount, ate_at,
  meal_type), `DeleteLogItem`. Mutations chain `DayLog` and return the whole day. No active household → 403;
  another user's or household's line → 404; bad amount or unknown food → 422 ("Amount must be more than 0",
  "Amount must be a finite number", "Unknown food").
- API: `GET /api/v1/log/{date}`, `POST /api/v1/log/{date}/items` `{meal_type, food_id, amount, ate_at?}`,
  `PATCH`/`DELETE /api/v1/log/items/{id}`. All answer `{date, meals: [{meal_type, lines, totals}], totals}`;
  a line is `{id, meal_type, ate_at ("HH:MM:SS" | null), food_id, food_name, amount, totals}` and totals are
  `{kcal, protein_g, carbs_g, fat_g, incomplete}`. In a PATCH a left-out field stays; only `ate_at` accepts null.
- `/auth/me` memberships carry `time_zone`.
- SPA: `api/log.ts`; `apiFetch` sends DELETE. `log/dates.ts` (`todayIn(timeZone)`, `addDays`), `log/useDay.ts`
  (loads a day; `apply(request)` shows the day a mutation answers with, or its error), `log/MealSection`,
  `log/LineItem` (inline edit of food, grams, time; delete), `log/AddLineForm` (food, then grams), `log/Totals`.
  Pages: `TodayLogPage` (`/log/` → `/log/<today>/`), `LogPage` (`/log/:date/`). "Log" link in the header, which
  now wraps on narrow screens. Test fixtures `ARROZ_LINE` and `logDay()` in `test-utils.tsx`.
- Design system: `components/FoodCombobox` (`label`, `value`, `onChange(food | null)`), searching from 2
  characters after 250 ms; arrows, Enter and Escape; typing again reports null.
