# B5A — Planned meals and the planning view

## Scope
- New `planning` app (registered in `settings.py`, `api.py`, `tach.toml`; depends on accounts, catalog).
- No plan entity: the household has one timeline of `PlannedMeal` rows, at most one per (household, date, meal type).
  - Fields: household, date, meal_type (`MealType` enum, DB check), `people` (int ≥ 1), recipe (nullable),
    food (nullable) with amount, unit `g|kg|portion` and portion (as on recipe ingredients), note (text, may be blank).
  - DB checks: (recipe xor food) or non-blank note; amount/unit set iff food, > 0 and finite; portion iff unit = portion.
  - A recipe meal cooks `people` servings (1 serving per person). A food meal's amount is per person.
  - `people` defaults, when the request omits it on create, to the closest earlier planned meal's `people`, else the
    household's member count. Updates keep it unless sent.
  - Any date is allowed (past or future). Soft-deleted recipes stay on meals; the picker offers listed recipes only.
- API (`/api/v1/planned-meals`):
  - `GET ?from=&to=` (`to >= from`, else 422): meals in range, ordered by date then meal type.
  - `PUT /{date}/{meal_type}`: upsert `{recipe_id | food_id+amount+unit+portion_id, note, people?}`.
  - `DELETE /{date}/{meal_type}`: 204; 404 when absent.
  - `GET /current-window`: `{from, to, meal_types, empty}` — window from the most recent `start_weekday` (today
    included, household time zone) for `length_days`; `empty` = default-meal-type slots in it with no meal.
  - Window computation is a pure function in `planning/domain` (B6/B12 reuse it).
- SPA:
  - `/plan/?from=&to=`: grid of days × meal types; rows = default meal types plus any meal type with entries in range.
    Both dates editable; prev/next shift by the range length. Without params: the current window.
  - Cell editor: `FoodCombobox` (foods and recipes), quantity fields for foods, people, note; clear. Each change saves
    its own cell (no Save button). Phone: stacked by day.
  - Dashboard card "Plan this week" while `current-window.empty > 0`, linking to `/plan/?from=&to=`.
  - Nav link "Plan".

## Contract (api and ui are built in parallel)
- Meal JSON: `{date, meal_type, people, recipe: {id, name, deleted} | null, food: {id, name} | null, amount, unit,
  portion: {id, name} | null, grams, note}`.
- PUT body: `{recipe_id?, food_id?, amount?, unit?, portion_id?, note, people?}`; answers the meal JSON (200).
- Errors: 422 `{"detail": msg}` (English).
- UI files: `web/src/api/plannedMeals.ts`, `web/src/plan/*`, `web/src/pages/PlanPage.tsx`, dashboard card in
  `web/src/plan/PlanPromptCard.tsx`.

## Acceptance criteria
- With defaults "Sunday, 7 days, lunch+dinner", on Wednesday the dashboard links to last Sunday–Saturday; the card
  disappears once all 14 slots have a meal.
- Pizza 300 g with note "Ana's birthday" on a future Friday dinner shows in the grid; reload shows the same.
- A note-only meal saves; an empty meal (no recipe, food or note) is rejected with 422.
- A 5-day range shows 5 days; prev/next move by 5 days.
- Other households' meals are invisible (404/absent).
- Grid usable on a phone (stacked by day).

## Handoff notes
