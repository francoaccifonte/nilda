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
