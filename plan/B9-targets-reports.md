# B9 — Targets and nutrition reports

## Scope
- Per-user profile (sex, birth year, height, weight, activity level, goal) → suggested targets
  (Mifflin-St Jeor + macro split); every target editable. Targets for all README nutrients.
- `/reports/`: range picker (day, week, month, custom). Per nutrient: daily average vs target, status
  `under | ok | over` with tolerance (default ±10%, configurable), chart of daily values vs target line.
- Top 5 contributing foods/recipes for each nutrient over target and for protein/fiber under target.
- Days without logs excluded from averages and listed.
- Reports read stored per-user, per-day nutrient aggregates, refreshed on log writes; history is never recomputed.
- Plan view (B5) shows, via `journal.public`, planned per-person macros vs targets; generator soft preference (B6) activated.

## Acceptance criteria
- A user with a 2000 kcal target logging 2400 kcal/day for a week sees kcal "over" (+20%) and the foods causing it.
- A day with no log does not drag the average down; it is listed as missing.
- Changing tolerance to ±25% turns that status to "ok".
- Unknown nutrients render "incomplete", not 0.

## Handoff notes
