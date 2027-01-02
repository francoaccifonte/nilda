# R5 — Curated portions

## Status
Done — #72

## Scope
- A food is either weighed (g, kg) or counted. A counted food has one portion: a Spanish label for one of it
  ("unidad", "diente", "feta", "lata") and what it weighs. A weighed food has none.
- Seed: `apps/catalog/seed/portions.csv` keeps one portion for each food counted whole (fruits, vegetables, eggs,
  rolls, cans…), with USDA's weight for one (the medium size when USDA lists several). It drops cups, spoons, ounces
  and "NLEA serving". `devtools/usda_portions.py` is removed: the curated file is the source now.
- `catalog.Portion`: unique per food (was per food and description). `load_foods` upserts a food's portion by food.
- Migration: recipe ingredients and log lines in a portion move to its grams (`amount × grams`, unit `g`), then
  every USDA portion is deleted, for `load_foods` to load the curated ones.
- The unit picker lists g, kg and the food's portion. The food page shows it: "1 unidad pesa 201 g".

## Acceptance criteria
- "Palta" offers g, kg and "unidad" (201 g); 0.5 unidad is 100.5 g.
- After migrating, a line logged as 2 × "1 large" egg (50 g) reads 100 g.
- Unit tests: the migration (portion lines to grams, plain lines untouched, portions deleted), one portion per
  food, and `load_foods` renaming a food's portion.

## Handoff notes
- `portions.csv` went from 1152 USDA portions to 109 curated ones, at most one per food.
- Migrations: `journal.0004` (log lines to grams) and `catalog.0005` (ingredients to grams, then USDA portions deleted). `catalog.0005` is non-atomic: Postgres refuses the constraint change with pending FK triggers.
- Follow-ups: portion on `Food` is R6; editing a custom food's unit is R7.
