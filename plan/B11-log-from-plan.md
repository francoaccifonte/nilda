# B11 — Log from plan

## Scope
- On the day log, planned meals for that date appear as suggestions: "Ate as planned" logs the recipe (1 serving) or
  the food (its amount) via `journal.public`, editable, and links the log line to the planned meal. Note-only meals
  offer only "Ate something else".
- "Ate something else" opens normal logging; the planned meal is marked as skipped.
- "Repeat a previous meal": copy a past meal's log lines to today.
- `/plan/` shows per-meal status: planned / eaten / skipped.
- Recipe `last_cooked` updated via `catalog.public` from eaten planned meals (feeds B6 repetition rule).

## Acceptance criteria
- One tap logs a planned lunch; day totals update and the plan shows it as eaten.
- Skipped meals appear as skipped in `/plan/` and calendar.
- A recipe eaten yesterday is not proposed by Generate within the no-repeat window.

## Handoff notes
