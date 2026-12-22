import { useCallback, useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";

import { addLine, type MealType } from "../api/log";
import { createRecipe, type Recipe } from "../api/recipes";
import Button from "../components/Button";
import Dialog from "../components/Dialog";
import FoodCombobox, { type Picked } from "../components/FoodCombobox";
import RecipeForm from "../recipes/RecipeForm";
import { readQuantity } from "./quantity";
import QuantityFields from "./QuantityFields";
import { usePortions } from "./usePortions";
import type { Apply } from "./useDay";

/**
 * Picks a food or a recipe, then its amount and unit, and logs it in the meal.
 * "New home-made recipe" creates one in a dialog and picks it.
 */
export default function AddLineForm({
  date,
  mealType,
  apply,
}: {
  date: string;
  mealType: MealType;
  apply: Apply;
}) {
  const { t } = useTranslation();
  const [food, setFood] = useState<Picked | null>(null);
  const portions = usePortions(food && !food.recipe ? food.id : null);
  // A new key empties the fields once a line is added.
  const [added, setAdded] = useState(0);
  const [creating, setCreating] = useState(false);
  // A new key shows the created recipe in the search field.
  const [created, setCreated] = useState(0);
  const stopCreating = useCallback(() => setCreating(false), []);

  function pickCreated(recipe: Recipe) {
    setFood({ id: recipe.id, name: recipe.name, recipe: true });
    setCreated(created + 1);
    setCreating(false);
  }

  async function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!food) return;
    const quantity = readQuantity(new FormData(event.currentTarget));
    const eaten = food.recipe ? { recipe_id: food.id } : { food_id: food.id };
    const line = { meal_type: mealType, ...eaten, ...quantity };
    if (await apply(addLine(date, line))) {
      setFood(null);
      setAdded(added + 1);
    }
  }

  return (
    <form
      key={added}
      aria-label={t("log.addTo", {
        meal: t(`planDefaults.mealType.${mealType}`),
      })}
      onSubmit={add}
      className="mt-3 flex flex-wrap items-end gap-x-2"
    >
      <div className="min-w-0 flex-1 basis-48">
        <FoodCombobox
          key={created}
          label={t("log.food")}
          value={food}
          onChange={setFood}
          withRecipes
          onNewRecipe={() => setCreating(true)}
        />
      </div>
      <QuantityFields
        key={`${food?.recipe ? "recipe" : "food"}-${food?.id}`}
        portions={portions}
        recipe={food?.recipe}
        amount={food?.recipe ? 1 : undefined}
      />
      <Button type="submit" className="mb-3" disabled={!food || !portions}>
        {t("log.add")}
      </Button>
      {creating && (
        <Dialog title={t("log.newRecipe")} onClose={stopCreating}>
          <RecipeForm
            title={t("log.newRecipe")}
            save={createRecipe}
            onSaved={pickCreated}
            cancel={
              <Button variant="secondary" onClick={stopCreating}>
                {t("recipes.cancel")}
              </Button>
            }
          />
        </Dialog>
      )}
    </form>
  );
}
