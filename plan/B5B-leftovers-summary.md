# B5B — Leftovers and the day summary

## Scope
- `PlannedMeal.leftover_of` (nullable FK to the source meal, cascade delete). DB check: a leftover has no recipe and
  no food (the note stays optional).
- "Cook extra for…" on a recipe meal picks later meal slots (later date, or same date and later meal type, in
  `MealType` order). Each target row has its own `people`.
- Only recipe meals are sources. A target slot that already has a meal is rejected with 422.
- Source cooked servings = its `people` + its targets' `people`. Targets show "leftovers: <recipe>".
- Clearing or deleting the source deletes its leftovers; changing the source's recipe carries to its leftovers.
- API: `PUT /api/v1/planned-meals/{date}/{meal_type}/leftovers` with `{targets: [{date, meal_type, people?}]}`
  replaces the source's target set. Meal JSON gains `leftover_of: {date, meal_type} | null` and `cooked_servings`
  (recipe sources only).
- Day summary: `GET ?from=&to=` gains `days: [{date, kcal, protein_g, carbs_g, fat_g, incomplete}]`, per person:
  recipe meals and leftovers add the recipe's per serving; food meals add the amount's nutrition. Note-only meals,
  and incomplete recipes or foods, mark the day incomplete.
- SPA: "Cook extra for…" picker on recipe cells; leftover cells; per-day macros under each day.

## Contract (api and ui are built in parallel)
- Meal JSON (B5A's plus two fields): `{date, meal_type, people, recipe: {id, name, deleted} | null, food: {id, name} |
  null, amount, unit, portion: {id, name} | null, grams, note, leftover_of: {date, meal_type} | null,
  cooked_servings: number | null}`. A leftover has `leftover_of` set, `recipe` = its source's recipe, `food`,
  `amount`, `unit`, `portion`, `grams` null, its own `people` and `note`, and `cooked_servings` null.
  `cooked_servings` = `people` + its leftovers' `people` on a recipe meal; null otherwise.
- `GET /api/v1/planned-meals?from=&to=` → `{meals: [meal JSON], days: [{date, kcal, protein_g, carbs_g, fat_g,
  incomplete}]}`; `days` has one entry per date from `from` to `to`, per person; a macro is null when no meal of the
  day knows it (an empty day is 0 and not incomplete).
- `PUT /api/v1/planned-meals/{date}/{meal_type}/leftovers` body `{targets: [{date, meal_type, people?}]}` → 200 with a
  list of meal JSON: the source first, then its leftovers in slot order. Replaces the source's leftovers (`targets:
  []` removes them all). `people` left out (or null): a new leftover takes the source's, an existing one keeps its own.
- Plain `PUT /planned-meals/{date}/{meal_type}` on a leftover replaces it (it stops being a leftover); a PUT that turns
  a source into a food or note-only meal, and `DELETE` of a source, delete its leftovers.
- Errors (422 `{"detail": msg}`, English): `Only a recipe meal can have leftovers`, `Leftovers must be in later
  slots`, `The slot already has a meal`, `Each target slot can be listed once`, `People must be at least 1`; 404
  when the source slot is empty.
- UI files: `web/src/api/plannedMeals.ts`, `web/src/plan/*`, `web/src/pages/PlanPage.tsx`.

## Acceptance criteria
- Monday dinner for 2, cook extra for Tuesday lunch for 2 ⇒ Monday shows 4 servings cooked, Tuesday lunch shows
  "leftovers: <recipe>".
- Deleting Monday dinner removes Tuesday's leftovers.
- Picking an earlier slot or an already planned slot as a target is rejected with 422.
- A day with a recipe lunch and a food dinner shows the per-person sum, matching hand-computed values.
- A day with a note-only meal shows "incomplete".

## Handoff notes
- API (`apps/planning`):
  - `PlannedMeal.leftover_of` (FK self, null, cascade, `related_name="leftovers"`). DB: new check
    `planned_meal_leftover_has_no_content` (a leftover has no recipe and no food; amount/unit/portion follow from
    `planned_meal_quantity_iff_food`); `planned_meal_recipe_xor_food_or_note` also accepts a leftover without a note.
    Migration `0002_leftovers`. Same household of a leftover and its source is enforced by the use case only.
  - Domain (pure): `domain/leftovers.py` (`Slot(date, meal_type).is_after`, `LeftoverTarget(slot, people)`,
    `target_errors(source, targets)`), `domain/day_summary.py` (`Nutrition`, `UNKNOWN` (note-only), `of_food(per_100_g,
    grams)`, `of_serving(per_serving, incomplete)`, `DaySummary`, `day_summaries(start, end, [(date, Nutrition)])`;
    sums with `catalog.public.macros.sum_known`). `PlannedMealCard` gains `leftover_of: Slot | None` and
    `cooked_servings`.
  - `cards_of` reads a leftover's recipe from its source (so a source's new recipe carries) and sums the leftovers'
    `people` into `cooked_servings` on recipe meals.
  - Use cases: `SaveLeftovers(request, day, meal_type, targets)` (404 empty source; 422 non-recipe source, target
    errors, a target slot holding anything but this source's leftover; atomic replace). `ReadPlannedMeals` now answers
    `PlannedRange(meals, days)`; per person: recipe or leftover = `catalog.public.recipes.per_serving_of`, food =
    `nutrients_of` × `grams` / 100 (no new catalog function), note-only = unknown and incomplete. An incomplete recipe
    without ingredients counts 0 (its per-serving values are 0, not null) and marks the day incomplete.
    `SavePlannedMeal` clears `leftover_of` and, when the content has no recipe, deletes the slot's leftovers.
  - Paths: `PUT /planned-meals/{date}/{meal_type}/leftovers` in `views/leftovers.py` (own router, added in
    `router.py`) → list of meal JSON, source first. `GET /planned-meals` → `{meals, days}` (`PlannedRangeOut`).
  - `db/schema.sql` updated with the planning changes only.
- SPA: `api/plannedMeals.ts` (`PlannedMeal` gains `leftover_of`, `cooked_servings`; `PlanDay`, `PlanRange`
  (`listPlannedMeals` replies `{meals, days}`), `saveLeftovers(date, mealType, targets)`); `plan/usePlanRange`
  (window + range loading, `reload`; the page re-reads the range after every save instead of patching it, so
  leftovers, cooked servings and day macros follow); `plan/LeftoversPicker` ("Cook extra for…" in a recipe meal's
  dialog, not for food, note or leftovers: `CheckboxGroup` of the later shown slots that are empty or its own
  leftovers, a people field per picked slot (empty = API default); a pick saves at once, people on leaving the field;
  `PlanSlot`); `plan/PlanCell` ("N servings cooked" when ≠ people, "leftovers: <recipe>"); `plan/LeftoverEditor`
  (a leftover's dialog: recipe read-only, people saved through the source's `PUT …/leftovers` with the shown targets
  (others omit `people`, so they keep theirs), Clear, and "Plan something else" to switch to the normal
  `MealEditor`, empty, whose first save is the plain PUT); `plan/DayMacros` (per-person kcal/protein/carbs/fat under each day, null as unknown, "Incomplete").
  Tests in `pages/PlanPage.leftovers.test.tsx` and mirrored `plan/*.test.tsx`. No new design-system components.
