# R1 — USDA review aids

## Status
Not started

## Scope
- Seed: `apps/catalog/seed/foods.csv` gains `usda_name` (USDA's English description, e.g. "Tomato products,
  canned, sauce") right after `name`. Review data only: `load_foods` ignores it and `Food` doesn't store it.
- Devtools script: reads the SR Legacy `food.csv` and fills `usda_name` for every seeded `usda_id`.
  The raw USDA file is not committed; an id missing from it fails the script.
- API: `GET /api/v1/foods/{id}` adds `usda_id` (null for custom foods).
- Food detail: curated foods link to their FDC page (`https://fdc.nal.usda.gov/food-details/<usda_id>/nutrients`),
  opening in a new tab; custom foods show no link.

## Acceptance criteria
- Every row in `foods.csv` has a non-empty `usda_name`; re-running the script leaves the file unchanged.
- "Salsa de tomate" (170054) reads "Tomato products, canned, sauce" in the seed and links to FDC 170054.
- Unit tests for the script (fills names, fails on a missing id), the API field, and the link (shown for a curated
  food, absent for a custom one).

## Handoff notes
