import { useState } from "react";
import { useTranslation } from "react-i18next";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import {
  clearPlannedMeal,
  saveLeftovers,
  type PlannedMeal,
} from "../api/plannedMeals";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import TextField from "../components/TextField";
import { isLeftoverOf, type PlanSlot } from "./LeftoversPicker";

/**
 * A leftovers slot: its recipe, read-only, and its people, saved through the
 * source's leftovers (the shown ones; the others keep their people). Clearing
 * removes it; `onReplace` asks to plan another meal instead.
 */
export default function LeftoverEditor({
  meal,
  slots,
  onChange,
  onReplace,
}: {
  meal: PlannedMeal;
  slots: PlanSlot[];
  onChange: (meal: PlannedMeal | null) => void;
  onReplace: () => void;
}) {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const [error, setError] = useState<string | null>(null);
  const source = meal.leftover_of!;

  async function send(request: ReturnType<typeof clearPlannedMeal>) {
    try {
      const { status, data } = await request;
      if (status === 401) return setMe(null);
      if (status !== 200 && status !== 204) return setError(errorDetail(data));
      setError(null);
      onChange(status === 200 ? meal : null);
    } catch {
      setError(GENERIC_ERROR);
    }
  }

  function savePeople(people: number) {
    const targets = slots
      .filter((slot) => isLeftoverOf(slot.meal, source))
      .map((slot) =>
        slot.date === meal.date && slot.mealType === meal.meal_type
          ? { date: slot.date, meal_type: slot.mealType, people }
          : { date: slot.date, meal_type: slot.mealType },
      );
    void send(saveLeftovers(source.date, source.meal_type, targets));
  }

  return (
    <div>
      <p className="mb-3 font-medium">
        {t("plan.leftovers", { recipe: meal.recipe?.name })}
      </p>
      <div className="w-32">
        <TextField
          key={meal.people}
          label={t("plan.people")}
          type="number"
          min={1}
          step={1}
          defaultValue={meal.people}
          onBlur={(event) =>
            event.target.value !== String(meal.people) &&
            savePeople(Number(event.target.value))
          }
        />
      </div>
      {error && (
        <p role="alert" className="mb-3 text-accent">
          {error}
        </p>
      )}
      <div className="flex flex-wrap gap-3">
        <Button variant="secondary" onClick={onReplace}>
          {t("plan.replace")}
        </Button>
        <Button
          variant="secondary"
          onClick={() => void send(clearPlannedMeal(meal.date, meal.meal_type))}
        >
          {t("plan.clear")}
        </Button>
      </div>
    </div>
  );
}
