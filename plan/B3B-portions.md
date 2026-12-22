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
- Seed: `apps/catalog/seed/portions.csv` (1152 portions for 389 of the 390 foods; "Yogur griego natural entero"
  has none in USDA), written by `uv run python -m devtools.usda_portions <food_portion.csv>` from the
  FoodData Central SR Legacy 2018-04 CSV download (`usda_id` = FDC id; the raw file is not committed).
  A description is USDA's amount and measure as written, in English ("1 large", "0.5 cup, chopped", "4 oz"), and
  its grams are what that whole amount weighs; a description repeated for a food keeps its first weight.
- `catalog.Portion` (one model file): food (`related_name="portions"`), description, grams; unique per
  (food, description), grams finite and > 0, ordered by id (the seed's order). `load_foods --portions` upserts
  them by (food, description) after the foods and never deletes; it prints "Loaded N foods, M portions".
- Domain (pure): `catalog/domain/quantity.py`: `Unit` (`g|kg|portion`) and `Quantity(amount, unit,
  portion_grams)` with `.grams`.
- `catalog.public`: `units.Unit`; `portions.portions_of(food_id) -> list[PortionDTO(id, description, grams)]`;
  `portions.grams_of(food_id, unit, amount, portion_id) -> float | None` (None when the portion isn't the
  food's; no query for g and kg).
- `journal.LogItem` gains `unit` (default `g`, also for rows logged before) and nullable `portion`; `amount` is
  what was entered. DB checks: unit in the enum, portion set exactly when unit = portion.
  `journal/domain/portion.py` (`portion_error`) mirrors that check for the use cases.
- Use cases: `AddLogItem` takes `unit` (default `g`) and `portion_id`; `UpdateLogItem` changes take `unit` and
  `portion_id` and validate the line as changed (a new food keeps the old portion → 422). 422 messages:
  "Portion is required for the portion unit", "Portion is only allowed with the portion unit", "Unknown portion".
  `DayLog` converts every line to grams before the totals (one `portions_of` per food with a portion line, and
  one `grams_of` query per portion line).
- API: POST and PATCH accept `unit` and `portion_id` (PATCH can clear `portion_id` with null). A line adds
  `unit`, `portion` (`{id, description}` | null) and `grams`. `GET /api/v1/foods/{id}` adds
  `portions: [{id, description, grams}]` (empty for custom foods).
- SPA: `log/QuantityFields` (amount, then a unit picker: g, kg, then the food's portions; key it by food id),
  `log/usePortions` (loads them from the food detail; none on error), `log/quantity.ts` (`choiceOf(line)`,
  `readQuantity(form)`; picker values `g`, `kg`, `portion:<id>`). `AddLineForm` and `LineItem` use them; a line
  shows "0.5 kg" or "2 × 1 large" before its grams (lines in g show the grams once). Portion descriptions are
  shown as USDA wrote them, in every UI language.
