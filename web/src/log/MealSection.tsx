import { useId, useState } from "react";
import { useTranslation } from "react-i18next";

import type { Meal } from "../api/log";
import Button from "../components/Button";
import AddLineForm from "./AddLineForm";
import LineItem from "./LineItem";
import type { Apply } from "./useDay";

/** A meal's heading and kcal, its lines, and an add action that opens the form to log one. */
export default function MealSection({
  meal,
  date,
  apply,
}: {
  meal: Meal;
  date: string;
  apply: Apply;
}) {
  const { t, i18n } = useTranslation();
  const heading = useId();
  const form = useId();
  const [adding, setAdding] = useState(false);
  const name = t(`planDefaults.mealType.${meal.meal_type}`);
  const { kcal, incomplete } = meal.totals;
  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 1,
  });

  return (
    <section aria-labelledby={heading} className="border-b border-rule py-6">
      <div className="flex items-baseline justify-between gap-3">
        <h2 id={heading} className="font-serif text-[30px] tracking-[-0.01em]">
          {name}
        </h2>
        <span
          className={`text-sm font-semibold whitespace-nowrap ${incomplete ? "text-accent" : ""}`}
        >
          {t("log.kcal", {
            value: kcal === null ? t("foods.unknown") : number.format(kcal),
          })}
        </span>
      </div>
      {meal.lines.length > 0 && (
        <ul className="mt-2">
          {meal.lines.map((line) => (
            <LineItem key={line.id} line={line} apply={apply} />
          ))}
        </ul>
      )}
      <Button
        variant="add"
        aria-expanded={adding}
        aria-controls={form}
        onClick={() => setAdding(!adding)}
      >
        {t("log.addTo", { meal: name })}
      </Button>
      {adding && (
        <div id={form}>
          <AddLineForm date={date} mealType={meal.meal_type} apply={apply} />
        </div>
      )}
    </section>
  );
}
