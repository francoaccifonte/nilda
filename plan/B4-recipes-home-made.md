# B4 — Recipe manager + home made meals

## Scope
- `Recipe` (household, name, servings, prep minutes, steps markdown, tags, status `placeholder|complete`,
  rating 1–5, favorite, in_rotation), `RecipeIngredient` (food or unresolved free text, quantity, note).
- `/recipes/`: list with filters (tag, favorite, in rotation, status), create, edit, delete.
- Nutrition per serving; unresolved ingredients flagged and marked "incomplete".
- On a meal entry, "Mark as home made": creates (via `catalog.public`) a `placeholder` recipe named after the entry with its items as
  ingredients (servings = 1) and links the entry; if a recipe with that name exists, offer to link instead.
- Log a recipe in the journal: meal item = recipe + servings eaten (nutrition derived from the recipe).
- Placeholder recipes are listed in a "to complete" view.

## Acceptance criteria
- Logging "Milanesa con puré" with its items, marking it home made, yields a placeholder recipe with those
  ingredients and correct per-serving macros.
- Completing the recipe (steps, servings = 4, scaled ingredients) changes status to complete; logging
  1 serving of it adds ¼ of recipe totals to the day.
- Recipe with one free-text ingredient shows "incomplete" nutrition.
- Recipes are shared among household members and invisible to other households.

## Handoff notes
