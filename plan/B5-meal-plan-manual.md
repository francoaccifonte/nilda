# B5 — Meal plan (manual, with leftovers)

## Scope
- `planning`: `MealPlan` (household, start date, length days, status `draft|active|done`), `PlanSlot`
  (date, meal type, kind `cook|leftover`, recipe, servings_cooked, servings_eaten, cook_slot for leftovers, locked).
- Domain aggregate `MealPlan` enforces: leftover slot is after its cook slot; recipe `keeps_as_leftover`;
  servings eaten across a batch ≤ servings cooked; leftover age ≤ household max (default 1 day).
- Create plan for the next period from household settings; custom start/length (week, two weeks, month).
- SPA `/plans/:id`: grid days × meal types; pick recipe for a slot, set servings (default = people count);
  "Cook extra for…" on a cook slot: choose target slot(s), servings_cooked increases accordingly and target slots
  become leftover slots shown linked to the source. Clear slot (clearing a cook slot clears its leftovers).
- Plan summary: planned macros per person per day.
- One active plan per overlapping period.

## Acceptance criteria
- Settings "Sunday, 7 days, lunch+dinner": "New plan" on Wednesday creates next Sunday's plan with 14 empty slots.
- Monday dinner "Lentil stew" for 2 people, cook extra for Tuesday lunch ⇒ Monday shows "cook 4 servings",
  Tuesday lunch shows "leftovers: Lentil stew".
- A leftover slot two days later is rejected with max age 1 and accepted with max age 2.
- Clearing Monday dinner clears Tuesday lunch.
- Overlapping active plan rejected with a clear message; grid usable at 360 px.

## Handoff notes
