# B5 — Meal plan (manual)

## Scope
- `MealPlan` (household, start date, length days, status `draft|active|done`), `PlanSlot`
  (date, meal type, recipe nullable, servings, locked).
- Create a plan for the next period using household settings (start weekday, length, meal types);
  custom start/length allowed (week, two weeks, month).
- `/plans/<id>/`: grid days × meal types; pick a recipe per slot (typeahead), set servings
  (default = household people count), clear a slot.
- Plan list; one active plan per overlapping period enforced.
- Plan summary: per-day planned macros per person.

## Acceptance criteria
- With settings "Sunday, 7 days, lunch+dinner", "New plan" on Wednesday creates the plan starting next Sunday with 14 empty slots.
- Choosing recipes fills the grid; reload shows the same plan.
- Creating an overlapping active plan is rejected with a clear message.
- Grid is usable on a phone (stacked by day).

## Handoff notes
