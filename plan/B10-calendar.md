# B10 — Calendar

## Scope
- SPA `/calendar/:yyyy/:mm` month view and a week view; week starts on household plan weekday; locale-aware dates.
- Each day: planned slots (cook and leftover, from the planning API), logged meals (journal API), kcal adherence
  color for the current user (reports API).
- Click a day → day log; click a planned slot → plan.
- No backend app; add list endpoints to `journal`/`planning` HTTP APIs only if missing.

## Acceptance criteria
- A month with an active plan shows its recipes on the right dates and meal types; leftovers marked as such.
- Days with logs show adherence color; days without show neutral.
- Month/week navigation works; today highlighted in household time zone.

## Handoff notes
