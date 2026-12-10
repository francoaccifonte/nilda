# B7 — Grocery list

## Scope
- `planning`: `GroceryList` (per plan), `GroceryItem` (food or free text, grams + display unit, aisle, checked, manual).
- Build from the plan's **cook** slots only: `catalog.public.recipe_ingredients_in_grams(recipe, servings_cooked)`,
  summed per Food, shown in friendly units (g→kg, ml→l, pieces when a "unit" portion exists);
  non-convertible lines listed separately with original text.
- Pantry staples (household list) excluded, shown collapsed.
- Aisle grouping from Food category (mapping, editable per household); aisle names translated.
- Mobile check-off, manual items, "Copy as text" (WhatsApp-friendly, in the user's language).
- Rebuild after plan changes keeps manual items and checked state of unchanged items.
- Duplicates across sources (branded vs generic) are acceptable.

## Acceptance criteria
- Two recipes sharing onions list onions once with the summed quantity.
- A dinner cooked for 4 (2 now + 2 leftovers) contributes 4 servings; its leftover lunch contributes nothing.
- Salt marked as staple is not in the main list.
- Checked items stay checked after a rebuild that did not change them.
- Copied text is one line per item, grouped by aisle.

## Handoff notes
