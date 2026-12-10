# B4 — Recipe manager + home made meals

## Scope
- `catalog`: `Recipe` (household, name, servings, prep minutes, steps markdown, tags, status `placeholder|complete`,
  rating 1–5, favorite, in_rotation, keeps_as_leftover default true), `RecipeIngredient`
  (food or unresolved free text, quantity, note).
- SPA `/recipes`: list with filters (tag, favorite, in rotation, status), create, edit, delete.
- Nutrition per serving; unresolved ingredients make it "incomplete".
- "Mark as home made" on a meal entry: `journal` calls `catalog.public.create_placeholder_recipe(name, items)`
  (servings = 1) and stores the recipe id on the entry; an existing recipe with that name is offered instead.
- Log a recipe in the journal: meal item = recipe + servings eaten.
- "To complete" view of placeholder recipes.
- `catalog.public`: `get_recipes(ids)`, `list_plannable_recipes(household_id)`, `recipe_nutrition(id)`,
  `recipe_ingredients_in_grams(id, servings)`.

## Acceptance criteria
- Logging "Milanesa con puré" with items and marking it home made creates a placeholder recipe with those
  ingredients and correct per-serving macros.
- Completing it (steps, servings = 4) sets status complete; logging 1 serving adds ¼ of recipe totals.
- A free-text ingredient makes nutrition "incomplete".
- Recipes are shared within the household and invisible to others.

## Handoff notes
