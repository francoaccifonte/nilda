import { useTranslation } from "react-i18next";

import type { Ingredient } from "../api/recipes";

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
    <ul className="flex flex-col gap-1">
      {ingredients.map((ingredient, index) => {
        const amount = number.format(ingredient.amount);
        const entered = ingredient.portion
          ? t("log.portions", {
              value: amount,
              portion: ingredient.portion.description,
            })
          : ingredient.unit === "kg" && t("log.kilograms", { value: amount });
        return (
          <li key={index} className="flex flex-wrap gap-x-2">
            <span className="break-words">{ingredient.food_name}</span>
            <span className="text-sm text-gray-700">
              {entered && `${entered} · `}
              {t("log.amount", { value: number.format(ingredient.grams) })}
            </span>
          </li>
        );
      })}
    </ul>
  );
}
