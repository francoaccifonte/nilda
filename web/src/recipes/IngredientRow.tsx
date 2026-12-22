import { useEffect } from "react";
import { useTranslation } from "react-i18next";

import type { FoodSummary } from "../api/foods";
import Button from "../components/Button";
import FoodCombobox from "../components/FoodCombobox";
import QuantityFields from "../log/QuantityFields";
import { usePortions } from "../log/usePortions";

/** A food, then its amount and unit; the fields sit in the recipe form. */
export default function IngredientRow({
  number,
  food,
  amount,
  unit,
  onFood,
  onLoading,
  onRemove,
}: {
  /** Its place in the list, from 1. */
  number: number;
  food: FoodSummary | null;
  amount?: number;
  /** A picker value, as `choiceOf` gives it, for the first food only. */
  unit?: string;
  onFood: (food: FoodSummary | null) => void;
  /** Whether the food's portions are still loading. */
  onLoading: (loading: boolean) => void;
  onRemove: () => void;
}) {
  const { t } = useTranslation();
  const { portions, error: portionsError } = usePortions(food?.id ?? null);
  const loading = portions === null;

  useEffect(() => onLoading(loading), [loading, onLoading]);

  return (
    <fieldset className="flex flex-wrap items-end gap-x-2">
      <legend className="sr-only">{t("recipes.ingredient", { number })}</legend>
      <div className="min-w-0 flex-1 basis-48">
        <FoodCombobox label={t("log.food")} value={food} onChange={onFood} />
      </div>
      <QuantityFields
        key={food?.id}
        portions={portions}
        portionsError={portionsError}
        amount={amount}
        unit={unit}
      />
      <Button
        variant="secondary"
        className="mb-3"
        aria-label={t("recipes.removeIngredient", { number })}
        onClick={onRemove}
      >
        ×
      </Button>
    </fieldset>
  );
}
