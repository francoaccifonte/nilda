import { useRef, useState } from "react";
import { useTranslation } from "react-i18next";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { MEAL_TYPES, type MealType } from "../api/planDefaults";
import {
  saveLeftovers,
  type LeftoverTarget,
  type PlannedMeal,
  type Slot,
} from "../api/plannedMeals";
import { useAuth } from "../auth/context";
import CheckboxGroup from "../components/CheckboxGroup";
import TextField from "../components/TextField";

/** A slot the page shows, named as the page shows it. */
export type PlanSlot = {
  date: string;
  mealType: MealType;
  label: string;
  meal: PlannedMeal | null;
};

const keyOf = (date: string, mealType: string) => `${date}/${mealType}`;

/** The meal is leftovers of the meal in `source`'s slot. */
export const isLeftoverOf = (meal: PlannedMeal | null, source: Slot) =>
  meal?.leftover_of?.date === source.date &&
  meal.leftover_of.meal_type === source.meal_type;

const later = (slot: PlanSlot, source: PlannedMeal) =>
  slot.date > source.date ||
  (slot.date === source.date &&
    MEAL_TYPES.indexOf(slot.mealType) > MEAL_TYPES.indexOf(source.meal_type));

/**
 * "Cook extra for…": picks the later shown slots, empty or already this
 * recipe meal's leftovers, with optional people each. Each change saves them.
 */
export default function LeftoversPicker({
  source,
  slots,
  onSaved,
}: {
  source: PlannedMeal;
  slots: PlanSlot[];
  onSaved: () => void;
}) {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const form = useRef<HTMLFormElement>(null);
  const ownLeftover = (meal: PlannedMeal | null) => isLeftoverOf(meal, source);
  const options = slots.filter(
    (slot) => later(slot, source) && (!slot.meal || ownLeftover(slot.meal)),
  );
  const [selected, setSelected] = useState(() =>
    options
      .filter((slot) => ownLeftover(slot.meal))
      .map((slot) => keyOf(slot.date, slot.mealType)),
  );
  const [error, setError] = useState<string | null>(null);

  async function save(keys = selected) {
    const fields = new FormData(form.current!);
    const targets = options
      .filter((slot) => keys.includes(keyOf(slot.date, slot.mealType)))
      .map((slot): LeftoverTarget => {
        const people = fields.get(keyOf(slot.date, slot.mealType)) as string;
        return {
          date: slot.date,
          meal_type: slot.mealType,
          ...(people && { people: Number(people) }),
        };
      });
    try {
      const { status, data } = await saveLeftovers(
        source.date,
        source.meal_type,
        targets,
      );
      if (status === 401) return setMe(null);
      if (status !== 200) return setError(errorDetail(data));
      setError(null);
      onSaved();
    } catch {
      setError(GENERIC_ERROR);
    }
  }

  if (options.length === 0) return null;
  return (
    <form
      ref={form}
      aria-label={t("plan.cookExtra")}
      className="mt-4"
      onSubmit={(event) => event.preventDefault()}
    >
      <CheckboxGroup
        legend={t("plan.cookExtra")}
        options={options.map((slot) => ({
          value: keyOf(slot.date, slot.mealType),
          label: slot.label,
        }))}
        selected={selected}
        onChange={(keys) => {
          setSelected(keys);
          void save(keys);
        }}
      />
      <div className="flex flex-wrap gap-x-4">
        {options
          .filter((slot) => selected.includes(keyOf(slot.date, slot.mealType)))
          .map((slot) => (
            <div key={keyOf(slot.date, slot.mealType)} className="w-40">
              <TextField
                key={slot.meal?.people}
                label={t("plan.peopleFor", { slot: slot.label })}
                name={keyOf(slot.date, slot.mealType)}
                type="number"
                min={1}
                step={1}
                defaultValue={slot.meal?.people}
                onBlur={(event) =>
                  event.target.value !== String(slot.meal?.people ?? "") &&
                  void save()
                }
              />
            </div>
          ))}
      </div>
      {error && (
        <p role="alert" className="mb-3 text-accent">
          {error}
        </p>
      )}
    </form>
  );
}
