import { useId } from "react";
import { useTranslation } from "react-i18next";

import type { Meal } from "../api/log";
import AddLineForm from "./AddLineForm";
import LineItem from "./LineItem";
import Totals from "./Totals";
import type { Apply } from "./useDay";

export default function MealSection({
  meal,
  date,
  apply,
}: {
  meal: Meal;
  date: string;
  apply: Apply;
}) {
  const { t } = useTranslation();
  const heading = useId();

  return (
    <section
      aria-labelledby={heading}
      className="border-t border-rule-soft py-3"
    >
      <h2 id={heading} className="text-lg font-semibold">
        {t(`planDefaults.mealType.${meal.meal_type}`)}
      </h2>
      <Totals totals={meal.totals} />
      {meal.lines.length > 0 && (
        <ul className="my-3 flex flex-col gap-3">
          {meal.lines.map((line) => (
            <LineItem key={line.id} line={line} apply={apply} />
          ))}
        </ul>
      )}
      <AddLineForm date={date} mealType={meal.meal_type} apply={apply} />
    </section>
  );
}
