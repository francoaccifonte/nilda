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
- API (`apps/planning`; tach: depends on accounts, catalog):
  - `planning.PlannedMeal` (`models/planned_meal.py`): household, date, meal_type, people (int), recipe, food, amount
    (float, null), unit (`g|kg|portion`, blank without a food), portion, note. DB: unique `planned_meal_one_per_slot`
    (household, date, meal_type); checks `planned_meal_meal_type_is_known`, `planned_meal_people_is_positive` (≥ 1),
    `planned_meal_recipe_xor_food_or_note` (not both; else a note with a non-space character),
    `planned_meal_quantity_iff_food` (food ⇔ amount > 0 finite and a known unit), `planned_meal_portion_iff_portion_unit`.
    Recipe/food/portion cascade on hard delete only (recipes are soft-deleted).
  - Queryset: `in_order()` (date, then `MealType` order via a `Case` alias); `before(household, day, meal_type)`:
    the household's meals in earlier slots (`in_order().before(...).last()` = closest earlier).
  - Domain (pure): `domain/window.py` (`current_window(today, start_weekday, length_days) -> (start, end)`, weekdays
    from Monday, today included; `empty_slots(start, end, meal_types, filled)`; `Window`), `domain/meal_content.py`
    (`MealContent`, `content_errors`, `people_error`), `domain/planned_meal_card.py` (`PlannedMealCard`, `RecipeRef`,
    `Ref`).
  - Use cases: `ReadPlannedMeals(request, start, end)`, `SavePlannedMeal(request, day, meal_type, content, people)`
    (upsert; replaces recipe/food/amount/unit/portion/note; `people` None keeps the row's, a new row takes the
    closest earlier meal's, else `len(members(household))`), `DeletePlannedMeal(request, day, meal_type)`,
    `CurrentWindow(request)` (today = `timezone.now()` in the household time zone; plan defaults from
    `accounts.public.plan_defaults`). `use_cases/planned_meal_cards.py`: `cards_of(household, meals)` names recipes,
    foods and portions and weighs the amount.
  - `catalog.public.recipes.names_of(household, ids) -> {id: RecipeNameDTO(id, name, deleted)}` (deleted included).
  - Paths (`views/planned_meals.py`, auth required, 403 without a household): `GET /planned-meals?from=&to=` → list
    of meal JSON; `GET /planned-meals/current-window` → `{from, to, meal_types, empty}`;
    `PUT /planned-meals/{date}/{meal_type}` → meal JSON (200); `DELETE` same path → 204, 404 when empty.
    Meal JSON as in the contract; `portion.name` is the portion's description; `grams` = one person's amount in
    grams, null without a food. PUT body: `note` defaults to `""`, a food's `unit` defaults to `g`; `people: null`
    is the same as left out. Bad date or meal type in the path: 422 from Ninja.
  - 422 messages: `to must be on or after from`, `A meal needs a recipe, a food or a note`,
    `A meal has a recipe or a food, not both`, `Amount, unit and portion are only for foods`,
    `A food needs an amount and a unit`, `Amount must be a finite number`, `Amount must be more than 0`,
    `Portion is required for the portion unit`, `Portion is only allowed with the portion unit`,
    `People must be at least 1`, `Unknown recipe` (not listed: other household or deleted), `Unknown food`,
    `Unknown portion`.
- SPA: `api/plannedMeals.ts` (`listPlannedMeals`, `savePlannedMeal` (PUT; `api/client.ts` now allows PUT),
  `clearPlannedMeal`, `getCurrentWindow`); `plan/MealEditor` (FoodCombobox with recipes, `log/QuantityFields` for a
  food, people, note, Clear; selects and picks save at once, text fields on leaving them once changed or on closing the editor; emptying
  the combobox saves the meal note-only; a food waits
  for its amount and portions; people omitted until entered, so the API defaults it), `plan/PlanCell` (slot summary:
  recipe name with "Deleted recipe", food + amount, note, people; opens the editor in a `Dialog`),
  `plan/PlanPromptCard` (dashboard card while `empty > 0`); page `PlanPage` (`/plan/?from=&to=`, redirects to the
  current window without them; day columns from `md` on via subgrid, stacked by day below); `log/dates.datesBetween`;
  nav link "Plan" in `nav/MainNav`. The `plan.*` strings live in `i18n/locales/plan.<lang>.json` (merged in
  `i18n/index.ts`; the main locale files hit the 200-line limit). Fixtures `PIZZA_DINNER`, `WINDOW` in
  `test-utils.tsx`. No new design-system components.
