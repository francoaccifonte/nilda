import { useTranslation } from "react-i18next";

import type { Ingredient } from "../api/recipes";
import { enteredLabel } from "../log/quantity";

/** Each ingredient's food, then what was entered and its grams. */
export default function IngredientList({
  ingredients,
}: {
  ingredients: Ingredient[];
}) {
  const { t, i18n } = useTranslation();
  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 1,
  });

  if (!ingredients.length) return <p>{t("recipes.noIngredients")}</p>;

  return (
    <ul>
      {ingredients.map((ingredient, index) => {
        const amount = number.format(ingredient.amount);
        const entered = enteredLabel(
          t,
          amount,
          ingredient.unit,
          ingredient.portion,
        );
        return (
          <li
            key={index}
            className="flex flex-wrap items-baseline justify-between gap-x-2 border-b border-rule-soft py-2.5"
          >
            <span className="break-words">{ingredient.food_name}</span>
            <span className="text-sm text-muted">
              {entered && `${entered} · `}
              {t("log.amount", { value: number.format(ingredient.grams) })}
            </span>
          </li>
        );
      })}
    </ul>
  );
}
