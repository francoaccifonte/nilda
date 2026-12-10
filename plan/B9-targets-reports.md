# B9 — Targets and nutrition reports

## Scope
- `journal`: `NutritionProfile` (sex, birth year, height, weight, activity level, goal) → suggested targets
  (Mifflin-St Jeor + macro split); every target editable; targets for all README nutrients.
- SPA `/reports`: range (day, week, month, custom); per nutrient daily average vs target, status
  `under | ok | over` with tolerance (default ±10%, configurable); chart of daily values vs target line.
- Top 5 contributing foods/recipes for nutrients over target and for protein/fiber under target.
- Days without logs excluded from averages and listed.
- `journal.public.get_targets(user_ids)`; planning uses it to show planned macros vs targets per member and to
  activate the generator's soft target fit (B6).

## Acceptance criteria
- 2000 kcal target, 2400 kcal/day logged for a week ⇒ kcal "over (+20%)" with the foods causing it.
- A day without logs does not lower the average and is listed as missing.
- Tolerance ±25% turns that status to "ok".
- Unknown nutrients render "incomplete", not 0.

## Handoff notes
