# B4B — Home made in the log

## Scope
- `journal.LogItem` gains a nullable `recipe` and the unit `serving`. DB checks: exactly one of food and recipe is set,
  and unit = serving exactly when recipe is set. The amount is the servings eaten, which can be a fraction (0.5).
- A recipe line's macros are its amount × the recipe's per-serving macros. An incomplete recipe makes the line, its
  meal and its day incomplete (the existing `incomplete` flag).
- Recipe lines point to the live recipe: editing a recipe changes the past days that logged it. Soft-deleted
  recipes still show on past days.
- `catalog.public`: search recipes, and the nutrition per serving of a set of recipes (deleted ones included).
- API: POST and PATCH of a line accept `recipe_id` in place of `food_id`. A line adds `recipe_id` and `recipe_name`;
  `food_id` and `food_name` are null on a recipe line.
- SPA:
  - Design system: `Dialog` (a native `<dialog>`, modal, in a portal so its form isn't nested in the log's).
  - The log's food combobox also lists the household's recipes, marked as recipes. Its last option, "New home-made
    recipe", opens the recipe form in a `Dialog`, empty.
  - Saving the dialog creates the recipe and selects it with 1 serving. The line is logged with the usual Add button.
  - A recipe line shows "1.5 servings" and links to the recipe.

## Acceptance criteria
- Logging 1 serving of a 4-serving recipe adds ¼ of the recipe's totals to the day.
- Logging a new home-made recipe from the day log creates the recipe and logs it in one flow; it then appears in
  `/recipes/`.
- A line of an incomplete recipe marks the day's totals incomplete.
- Deleting a logged recipe keeps the day's line and its totals.

## Handoff notes
