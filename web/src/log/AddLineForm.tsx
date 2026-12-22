import { useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";

import type { FoodSummary } from "../api/foods";
import { addLine, type MealType } from "../api/log";
import Button from "../components/Button";
import FoodCombobox from "../components/FoodCombobox";
import { readQuantity } from "./quantity";
import QuantityFields from "./QuantityFields";
import { usePortions } from "./usePortions";
import type { Apply } from "./useDay";

/** Picks a food, then its amount and unit, and logs it in the meal. */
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
  const [food, setFood] = useState<FoodSummary | null>(null);
  const portions = usePortions(food?.id ?? null);
  // A new key empties the fields once a line is added.
  const [added, setAdded] = useState(0);

  async function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!food) return;
    const quantity = readQuantity(new FormData(event.currentTarget));
    const line = { meal_type: mealType, food_id: food.id, ...quantity };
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
        <FoodCombobox label={t("log.food")} onChange={setFood} />
      </div>
      <QuantityFields key={food?.id} portions={portions} />
      <Button type="submit" className="mb-3" disabled={!food || !portions}>
        {t("log.add")}
      </Button>
    </form>
  );
}
