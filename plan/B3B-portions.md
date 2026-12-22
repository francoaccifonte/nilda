# B3B — Portions

## Scope
- Devtools script: reads the SR Legacy `weight` table for the seeded `usda_id`s and writes
  `apps/catalog/seed/portions.csv` (`usda_id, description, grams`). The raw USDA file is not committed.
- `catalog`: `Portion` (food, description, grams); `load_foods` also upserts portions.
- Units: `g`, `kg`, and the food's portions. No volume units; named measures ("1 cup", "1 tbsp") come as portions.
- `LogItem` gains `unit` (`g|kg|portion`) and nullable `portion` FK; migration defaults existing rows to `g`.
  DB check: `portion` set exactly when `unit = portion`. Use case: a portion of another food → 422.
- `catalog.public`: `grams_of(food_id, unit, amount, portion_id)`, `portions_of(food_id)`.
- Custom foods have no portions: only `g` and `kg`.
- Item form: unit/portion picker. A line shows what was entered ("2 × large") and the computed grams.

## Acceptance criteria
- User logs "2 eggs" (2 × "large") at breakfast; totals match hand-computed values from USDA data (fixtures).
- Unit tests for every unit and portion conversion, plus the 422 for a portion of another food.

## Handoff notes
