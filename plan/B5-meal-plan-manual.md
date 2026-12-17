# B5 — Meal plan (manual, with leftovers)

## Scope
- `MealPlan` (household, start date, length days, status `draft|active|done`), `PlanSlot`
  (date, meal type, recipe nullable, servings, locked, `leftover_of` slot nullable).
- Create a plan for the next period using household plan defaults (start weekday, length, meal types);
  custom start/length allowed (week, two weeks, month).
- `/plans/<id>/`: grid days × meal types; pick a recipe per slot (typeahead), set servings
  (default = plan people count), clear a slot.
- People count per plan, editable while planning; prefilled from the previous plan, else the member count.
- Leftovers: "Cook extra for…" on a slot picks later slot(s); the source slot's cooked servings include them,
  target slots show "leftovers: <recipe>". Clearing the source clears its leftovers.
- Plan list; one active plan per overlapping period enforced.
- Plan summary: per-day planned macros per person.

## Acceptance criteria
- With settings "Sunday, 7 days, lunch+dinner", "New plan" on Wednesday creates the plan starting next Sunday with 14 empty slots.
- Monday dinner for 2, cook extra for Tuesday lunch ⇒ Monday shows 4 servings cooked, Tuesday lunch shows leftovers.
- Choosing recipes fills the grid; reload shows the same plan.
- Creating an overlapping active plan is rejected with a clear message.
- Grid is usable on a phone (stacked by day).

## Handoff notes
