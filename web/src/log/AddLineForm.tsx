import { useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";

import type { FoodSummary } from "../api/foods";
import { addLine, type MealType } from "../api/log";
import Button from "../components/Button";
import FoodCombobox from "../components/FoodCombobox";
import TextField from "../components/TextField";
import type { Apply } from "./useDay";

/** Picks a food, then its grams, and logs it in the meal. */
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
  // A new key empties the fields once a line is added.
  const [added, setAdded] = useState(0);

  async function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!food) return;
    const amount = Number(new FormData(event.currentTarget).get("amount"));
    const line = { meal_type: mealType, food_id: food.id, amount };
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
      <div className="w-24">
        <TextField
          label={t("log.grams")}
          name="amount"
          type="number"
          step="any"
          required
        />
      </div>
      <Button type="submit" className="mb-3" disabled={!food}>
        {t("log.add")}
      </Button>
    </form>
  );
}
