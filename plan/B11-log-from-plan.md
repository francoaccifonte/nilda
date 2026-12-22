# B11 — Log from plan

## Scope
- On the day log, planned slots for that date appear as suggestions: "Ate as planned" logs the recipe via `journal.public`
  (1 serving by default, editable) and links the log line to the slot.
- "Ate something else" opens normal logging; slot marked as skipped.
- "Repeat a previous meal": copy a past meal's log lines to today.
- Plan view shows per-slot status: planned / eaten / skipped.
- Recipe `last_cooked` updated via `catalog.public` from eaten slots (feeds B6 repetition rule).

## Acceptance criteria
- One tap logs a planned lunch; day totals update and the plan shows it as eaten.
- Skipped slots appear as skipped in the plan and calendar.
- A recipe eaten yesterday is not proposed by Generate within the no-repeat window.

## Handoff notes
