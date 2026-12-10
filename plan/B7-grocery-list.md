# B7 — Grocery list

## Scope
- `GroceryList` (per plan), `GroceryItem` (food or free text, quantity grams + display unit, aisle, checked, manual).
- Build from plan: ingredients of non-leftover slots × (cooked servings / recipe servings), summed per Food, converted to friendly
  units (g→kg, ml→l, pieces when the Food has a "unit" portion); non-convertible lines listed separately with original text.
- Pantry staples (household list, e.g. salt, oil) excluded and shown collapsed.
- Aisle grouping from Food category (mapping table, editable per household).
- Mobile check-off (HTMX), manual items, "Copy as text" (WhatsApp-friendly).
- Rebuild after plan changes keeps manual items and checked state of unchanged items.

## Acceptance criteria
- A plan with two recipes sharing onions lists onions once with the summed quantity.
- Changing a slot's servings from 2 to 4 doubles that recipe's contribution after rebuild.
- A dinner cooked for 4 (2 + 2 leftovers) contributes 4 servings; its leftover lunch contributes nothing.
- Salt marked as staple does not appear in the main list.
- Checked items stay checked after a rebuild that did not change them.
- Copied text pastes as one line per item grouped by aisle.

## Handoff notes
