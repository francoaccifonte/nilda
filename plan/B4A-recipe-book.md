# B4A — Recipe book

## Scope
- `catalog`: `Recipe` (household, name, servings, notes, `deleted_at`) and `RecipeIngredient` (recipe, food, amount, unit
  `g|kg|portion`, portion nullable).
  - Servings: the number of one person's portions the recipe yields. A float, > 0 and finite (1.5 is allowed).
  - Notes: plain multi-line text, no markdown.
  - Names aren't unique. Ingredients are foods only: no free text, no recipes inside recipes.
  - DB checks on ingredients: amount > 0 and finite, unit in the enum, portion set exactly when unit = portion.
    Use cases also reject a portion of another food (422).
- Nutrition (pure domain): the recipe's total macros (kcal, protein, carbs, fat) are the sum of its ingredients, and
  per serving they are the total divided by servings. **Incomplete** is computed, never stored: the recipe has no
  ingredients, or an ingredient's food has an unknown macro.
- Soft delete: deleting sets `deleted_at`. A deleted recipe leaves the list and search but can still be read by id,
  so past log lines keep showing it. There's no restore.
- Recipes belong to the household: every member reads and edits them, and other households get 404.
- API: `GET /api/v1/recipes?q=&incomplete=`, `POST /api/v1/recipes`, `GET`, `PATCH` and `DELETE /api/v1/recipes/{id}`.
  The body has name, servings, notes and ingredients `[{food_id, amount, unit, portion_id}]`; PATCH replaces the
  ingredients.
- SPA:
  - Design system: `Dialog` (a native `<dialog>`, modal).
  - `recipes/RecipeForm`: name, servings, ingredient rows (food combobox and quantity fields, add and remove rows),
    notes. The page and the dialog use the same form.
  - `/recipes/`: name search and an "incomplete" filter; `/recipes/new/`; `/recipes/:id/` (ingredients, totals and
    per-serving macros, notes, the incomplete badge, delete); `/recipes/:id/edit/`.
- Deferred until the planner needs them, if ever: prep minutes, tags, rating, favorite, in_rotation, status.

## Acceptance criteria
- A recipe "Tarta de jamón y queso" with servings = 2 shows total macros and per-serving macros of half the total,
  matching hand-computed values.
- A recipe with no ingredients, or with an ingredient whose food has an unknown macro, shows "incomplete".
- A deleted recipe disappears from the list and is still returned by id.
- Recipes are shared among household members and invisible to other households.

## Handoff notes
