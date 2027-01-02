# B7 — Grocery list

## Scope
- `GroceryList` (household, from, to), `GroceryItem` (food or free text, quantity grams + display unit, aisle, checked, manual).
- "Build list" on `/plan/` for the range shown (opens `/groceries/?from=&to=`): ingredients of recipe meals ×
  (cooked servings / recipe servings) plus food meals' amount × people, leftovers excluded, summed per Food, converted to friendly
  units (g→kg, pieces via the Food's portions); non-convertible lines listed separately with original text.
- Pantry staples (household list, e.g. salt, oil) excluded and shown collapsed.
- Aisle grouping from Food category (mapping table, editable per household).
- Mobile check-off (HTMX), manual items, "Copy as text" (WhatsApp-friendly).
- Rebuild after planned meal changes keeps manual items and checked state of unchanged items.

## Acceptance criteria
- A range with two recipes sharing onions lists onions once with the summed quantity.
- Changing a meal's people from 2 to 4 doubles that recipe's contribution after rebuild.
- A dinner cooked for 4 (2 + 2 leftovers) contributes 4 servings; its leftover lunch contributes nothing.
- Salt marked as staple does not appear in the main list.
- Checked items stay checked after a rebuild that did not change them.
- Copied text pastes as one line per item grouped by aisle.

## Handoff notes
