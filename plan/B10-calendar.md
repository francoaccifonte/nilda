# B10 — Calendar

## Scope
- `/calendar/<yyyy>/<mm>/` month view and a week view; week starts on household plan weekday.
- Each day shows planned meals (from planner) and logged meals (from journal), plus a kcal adherence
  color for the current user (from nutrition reports).
- Click a day → day log; click a planned slot → plan.
- No backend app; the SPA page composes the `journal` and `planning` HTTP APIs.

## Acceptance criteria
- A month with an active plan shows its recipes on the right dates and meal types.
- Days with logs show adherence color; days without show neutral.
- Navigating months/weeks works and today is highlighted in household time zone.

## Handoff notes
