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
  - Design system: `TextAreaField`.
  - `recipes/RecipeForm`: name, servings, ingredient rows (food combobox and quantity fields, add and remove rows),
    notes. The page and the dialog use the same form.
  - `/recipes/`: name search and an "incomplete" filter; `/recipes/new/`; `/recipes/:id/` (ingredients, totals and
    per-serving macros, notes, the incomplete badge, delete); `/recipes/:id/edit/`.
- Deferred to B6: prep minutes, tags, rating, favorite, in_rotation. No stored status: incomplete is computed.

## Acceptance criteria
- A recipe "Tarta de jamón y queso" with servings = 2 shows total macros and per-serving macros of half the total,
  matching hand-computed values.
- A recipe with no ingredients, or with an ingredient whose food has an unknown macro, shows "incomplete".
- A deleted recipe disappears from the list and is still returned by id.
- Recipes are shared among household members and invisible to other households.

## Handoff notes
- `catalog.Recipe` (`models/recipe.py`): household, name (not unique), `search_name`, servings (float,
  DB check > 0 and finite), notes, `deleted_at`. `Recipe.objects.listed(household)` leaves out deleted recipes;
  `for_household` keeps them. `recipe.nutrition` (cached) needs `ingredients__food` and `ingredients__portion`
  prefetched for a list.
- `catalog.RecipeIngredient` (`models/recipe_ingredient.py`): recipe (`related_name="ingredients"`), food, amount,
  unit (`g|kg|portion`), portion; ordered by id; `.grams`. DB checks as on log lines.
- Domain (pure): `domain/recipe.py` (`RecipeDraft`, `IngredientDraft`, `recipe_errors`: name, servings, each
  ingredient's amount and portion/unit pairing; an error shared by ingredients is reported once) and
  `domain/recipe_nutrition.py` (`nutrition_of(ingredients, servings)` → `Nutrition(total, per_serving, incomplete)`
  over kcal, protein, carbs and fat, the same four macros the log reports).
- `use_cases/recipe_ingredients.py`: checks foods are visible to the household and portions are their food's, and
  that grams fit in a float; `replace_ingredients` deletes and re-creates them. Foods are looked up only once the
  draft's own errors are fixed.
- API (`views/recipes.py`): `GET /recipes?q=&incomplete=` (all recipes for an empty `q`, by name), `POST` (201),
  `GET`/`PATCH`/`DELETE /recipes/{id}` (DELETE answers 204). A recipe answers `servings, notes, deleted,
  ingredients [{food_id, food_name, amount, unit, portion, grams}], total, per_serving, incomplete`. Editing a
  deleted recipe is 404; reading it is not.
- SPA: `api/recipes.ts`; `recipes/RecipeForm` (`save`, `onSaved`, `cancel` node; stops its submit from reaching an
  outer form), `recipes/IngredientRow` (fields named `amount` and `unit`, read in row order by
  `recipes/ingredients.ts`), `recipes/IngredientList`, `recipes/useRecipe`; pages `RecipesPage` (filters in the URL:
  `q`, `incomplete=1`), `NewRecipePage`, `RecipePage`, `EditRecipePage`; `components/TextAreaField`. Save waits until
  every row has a food and its portions loaded.
