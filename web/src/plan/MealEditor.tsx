import { useEffect, useRef, useState, type SyntheticEvent } from "react";
import { useTranslation } from "react-i18next";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import type { MealType } from "../api/planDefaults";
import {
  clearPlannedMeal,
  savePlannedMeal,
  type PlannedMeal,
  type PlannedMealDraft,
  type PlanUnit,
} from "../api/plannedMeals";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import FoodCombobox, { type Picked } from "../components/FoodCombobox";
import TextAreaField from "../components/TextAreaField";
import TextField from "../components/TextField";
import { readQuantity } from "../log/quantity";
import QuantityFields from "../log/QuantityFields";
import { usePortions } from "../log/usePortions";

const pickOf = (meal: PlannedMeal | null): Picked | null =>
  meal?.recipe
    ? { id: meal.recipe.id, name: meal.recipe.name, recipe: true }
    : meal?.food
      ? { id: meal.food.id, name: meal.food.name }
      : null;

/**
 * Edits a slot's planned meal: a food or recipe, the food's quantity, people
 * and a note. Each change saves the slot; `onChange` gets the saved meal, or
 * null once cleared.
 */
export default function MealEditor({
  date,
  mealType,
  meal,
  onChange,
}: {
  date: string;
  mealType: MealType;
  meal: PlannedMeal | null;
  onChange: (meal: PlannedMeal | null) => void;
}) {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const form = useRef<HTMLFormElement>(null);
  const [picked, setPicked] = useState(() => pickOf(meal));
  const [error, setError] = useState<string | null>(null);
  // A text field changed since the last save.
  const edited = useRef(false);
  // A save waiting for the form to show the pick, or its food's portions.
  const pending = useRef(false);
  const food = picked && !picked.recipe ? picked : null;
  const { portions, error: portionsError } = usePortions(food?.id ?? null);
  const ready = !food || portions !== null;
  const sameFood = food !== null && meal?.food?.id === food.id;
  const unit = meal?.portion ? `portion:${meal.portion.id}` : meal?.unit;

  async function send(request: ReturnType<typeof clearPlannedMeal>) {
    try {
      const { status, data } = await request;
      if (status === 401) return setMe(null);
      if (status !== 200 && status !== 204) return setError(errorDetail(data));
      setError(null);
      onChange(status === 200 ? (data as PlannedMeal) : null);
    } catch {
      setError(GENERIC_ERROR);
    }
  }

  function save(node = form.current!, pick = picked) {
    const fields = new FormData(node);
    const people = fields.get("people") as string;
    const body: PlannedMealDraft = {
      note: fields.get("note") as string,
      ...(people && { people: Number(people) }),
    };
    if (pick?.recipe) body.recipe_id = pick.id;
    else if (pick) {
      // A food needs its amount: saving waits for it.
      if (!fields.get("amount")) return;
      const { amount, unit, portion_id } = readQuantity(fields);
      Object.assign(body, {
        food_id: pick.id,
        amount,
        unit: unit as PlanUnit,
        portion_id,
      });
    }
    void send(savePlannedMeal(date, mealType, body));
  }

  function request() {
    if (ready) save();
    else pending.current = true;
  }

  useEffect(() => {
    if (pending.current && ready) {
      pending.current = false;
      save();
    }
  });

  // Closing the editor saves a text field still being edited, as leaving it does.
  const latest = useRef({ save, ready });
  useEffect(() => {
    latest.current = { save, ready };
  });
  useEffect(() => {
    const node = form.current!;
    return () => {
      if (edited.current && latest.current.ready) latest.current.save(node);
    };
  }, []);

  function pick(next: Picked | null) {
    setPicked(next);
    // Saved once the form shows it; typing (null) saves nothing.
    if (next) pending.current = true;
  }

  function changed(event: SyntheticEvent<HTMLFormElement>) {
    const field = event.target as HTMLInputElement;
    // Emptying the food or recipe leaves only the note.
    if (field.role === "combobox" && !field.value.trim()) {
      if (meal?.recipe || meal?.food) save(form.current!, null);
      return;
    }
    if (!field.name) return;
    if (field.tagName === "SELECT") request();
    else edited.current = true;
  }

  function left(event: SyntheticEvent<HTMLFormElement>) {
    if (!(event.target as HTMLInputElement).name || !edited.current) return;
    edited.current = false;
    request();
  }

  return (
    <form
      ref={form}
      aria-label={t("plan.editor")}
      onSubmit={(event) => event.preventDefault()}
      onChange={changed}
      onBlur={left}
    >
      <FoodCombobox
        label={t("plan.what")}
        value={picked}
        onChange={pick}
        withRecipes
      />
      {food && (
        <div className="flex flex-wrap items-end gap-x-2">
          <QuantityFields
            key={food.id}
            portions={portions}
            portionsError={portionsError}
            amount={sameFood ? (meal?.amount ?? undefined) : undefined}
            unit={(sameFood && unit) || undefined}
          />
        </div>
      )}
      <div className="w-32">
        <TextField
          // Shows the people the API defaulted to once saved.
          key={meal?.people}
          label={t("plan.people")}
          name="people"
          type="number"
          min={1}
          step={1}
          defaultValue={meal?.people}
        />
      </div>
      <TextAreaField
        label={t("plan.note")}
        name="note"
        rows={2}
        defaultValue={meal?.note ?? ""}
      />
      {error && (
        <p role="alert" className="mb-3 text-accent">
          {error}
        </p>
      )}
      {meal && (
        <Button
          variant="secondary"
          onClick={() => void send(clearPlannedMeal(date, mealType))}
        >
          {t("plan.clear")}
        </Button>
      )}
    </form>
  );
}
