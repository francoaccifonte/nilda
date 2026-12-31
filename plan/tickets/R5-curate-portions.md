# R5 — Curated portions

## Scope
- A food is either weighed (g, kg) or counted. A counted food has one portion: a Spanish label for one of it
  ("unidad", "diente", "feta", "lata") and what it weighs. A weighed food has none.
- Seed: `apps/catalog/seed/portions.csv` keeps one portion for each food counted whole (fruits, vegetables, eggs,
  rolls, cans…), with USDA's weight for one (the medium size when USDA lists several). It drops cups, spoons, ounces
  and "NLEA serving". `devtools/usda_portions.py` is removed: the curated file is the source now.
- `catalog.Portion`: unique per food (was per food and description). `load_foods` upserts a food's portion by food.
- Migration: recipe ingredients and log lines in a portion move to its grams (`amount × grams`, unit `g`), then
  every USDA portion is deleted, for `load_foods` to load the curated ones.
- The UI is unchanged: the unit picker lists g, kg and the food's portion.

## Acceptance criteria
- "Palta" offers g, kg and "unidad" (201 g); 0.5 unidad is 100.5 g.
- After migrating, a line logged as 2 × "1 large" egg (50 g) reads 100 g.
- Unit tests: the migration (portion lines to grams, plain lines untouched, portions deleted), one portion per
  food, and `load_foods` renaming a food's portion.

## Later
- Move the portion onto `Food` (`unit_label`, `grams_per_unit`) and drop the table.
