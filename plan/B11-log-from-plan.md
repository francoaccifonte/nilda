# B11 — Log from plan

## Scope
- Day log shows that date's planned slots (planning API). "Ate as planned" → `planning` calls
  `journal.public.log_recipe(user, date, meal_type, recipe_id, servings)` and records the entry id on the slot.
  Works the same for cook and leftover slots.
- "Ate something else" opens normal logging; slot marked skipped. Skipping a cook slot asks whether its leftover
  slots are also skipped.
- "Repeat a previous meal": copy a past meal entry to today.
- Plan view and calendar show per-slot status: planned / eaten / skipped.
- Last-eaten dates come from `journal.public.last_eaten(household, recipe_ids)` (feeds the B6 no-repeat rule).

## Acceptance criteria
- One tap logs a planned lunch (leftovers); day totals update; plan shows it eaten.
- Skipping a cook slot with "also skip leftovers" marks both skipped.
- A recipe eaten yesterday is not proposed by Generate within the no-repeat window.
- `journal` has no import of `planning` (`tach check`).

## Handoff notes
