import { useCallback, useState } from "react";
import { useTranslation } from "react-i18next";

import type { MealType } from "../api/planDefaults";
import type { PlannedMeal } from "../api/plannedMeals";
import Button from "../components/Button";
import Dialog from "../components/Dialog";
import { enteredLabel } from "../log/quantity";
import LeftoverEditor from "./LeftoverEditor";
import LeftoversPicker, { type PlanSlot } from "./LeftoversPicker";
import MealEditor from "./MealEditor";

/**
 * A slot of the planning view: its meal type and what's planned, a recipe, a
 * food and its amount, leftovers, or only a note. Opens the slot's editor, and
 * a recipe meal's leftovers picker over the page's `slots`; `onChange` follows
 * each save.
 */
export default function PlanCell({
  date,
  day,
  mealType,
  meal,
  slots,
  onChange,
}: {
  date: string;
  /** The date, as the page shows it. */
  day: string;
  mealType: MealType;
  meal: PlannedMeal | null;
  slots: PlanSlot[];
  onChange: () => void;
}) {
  const { t, i18n } = useTranslation();
  const [open, setOpen] = useState(false);
  // Leftovers become another meal only once asked to.
  const [replacing, setReplacing] = useState(false);
  const close = useCallback(() => {
    setOpen(false);
    setReplacing(false);
  }, []);
  const saved = (meal: PlannedMeal | null) => {
    onChange();
    if (!meal) close();
  };
  const name = t(`planDefaults.mealType.${mealType}`);
  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 1,
  });

  let quantity: string | null = null;
  if (meal?.food && meal.amount !== null) {
    const amount = number.format(meal.amount);
    const portion = meal.portion && { description: meal.portion.name };
    quantity =
      enteredLabel(t, amount, meal.unit ?? "g", portion) ??
      t("log.amount", { value: amount });
  }
  const what =
    meal?.leftover_of && meal.recipe
      ? t("plan.leftovers", { recipe: meal.recipe.name })
      : (meal?.recipe?.name ?? meal?.food?.name);
  const cooked = meal?.cooked_servings ?? null;

  return (
    <div className="border-t border-rule-soft">
      <button
        type="button"
        className="flex min-h-11 w-full flex-col items-start py-2 text-left hover:bg-rule-soft/40"
        onClick={() => setOpen(true)}
      >
        <span className="text-xs font-semibold tracking-[0.12em] text-muted uppercase">
          {name}
        </span>
        {what && <span className="font-medium break-words">{what}</span>}
        {meal?.recipe?.deleted && (
          <span className="text-sm text-accent">{t("plan.deleted")}</span>
        )}
        {cooked !== null && cooked !== meal?.people && (
          <span className="text-sm text-muted">
            {t("plan.cooked", { count: cooked })}
          </span>
        )}
        {quantity && <span className="text-sm text-muted">{quantity}</span>}
        {meal?.note && (
          <span className="font-serif break-words italic">{meal.note}</span>
        )}
        {meal ? (
          <span className="text-sm text-muted">
            {t("plan.peopleCount", { count: meal.people })}
          </span>
        ) : (
          <span className="text-sm text-muted">{t("plan.empty")}</span>
        )}
      </button>
      {open && (
        <Dialog title={`${name} · ${day}`} onClose={close}>
          {meal?.leftover_of && !replacing ? (
            <LeftoverEditor
              meal={meal}
              slots={slots}
              onChange={saved}
              onReplace={() => setReplacing(true)}
            />
          ) : (
            <MealEditor
              date={date}
              mealType={mealType}
              meal={meal?.leftover_of ? null : meal}
              onChange={saved}
            />
          )}
          {meal?.recipe && !meal.leftover_of && (
            <LeftoversPicker source={meal} slots={slots} onSaved={onChange} />
          )}
          <div className="mt-4 flex justify-end">
            <Button onClick={close}>{t("plan.done")}</Button>
          </div>
        </Dialog>
      )}
    </div>
  );
}
