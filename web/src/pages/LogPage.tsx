import type { MouseEvent } from "react";
import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router";

import Card from "../components/Card";
import { addDays } from "../log/dates";
import MealSection from "../log/MealSection";
import Totals from "../log/Totals";
import { useDay } from "../log/useDay";

export default function LogPage() {
  const { t, i18n } = useTranslation();
  const { date = "" } = useParams();
  const { day, error, apply, pending } = useDay(date);
  // Leaving the day before a mutation answers would show its reply on the next one.
  const locked = {
    "aria-disabled": pending,
    onClick: (event: MouseEvent) => pending && event.preventDefault(),
  };

  const title =
    day &&
    new Intl.DateTimeFormat(i18n.resolvedLanguage, {
      dateStyle: "full",
      timeZone: "UTC",
    }).format(new Date(`${date}T00:00:00Z`));

  return (
    <Card title={title ?? undefined}>
      {error && (
        <p role="alert" className="mb-3 text-red-700">
          {error}
        </p>
      )}
      {day && (
        <>
          <nav className="mb-3 flex items-center gap-4">
            <Link
              to={`/log/${addDays(date, -1)}/`}
              aria-label={t("log.previous")}
              className="underline aria-disabled:opacity-50"
              {...locked}
            >
              {"←"}
            </Link>
            <Link
              to="/log/"
              className="underline aria-disabled:opacity-50"
              {...locked}
            >
              {t("log.today")}
            </Link>
            <Link
              to={`/log/${addDays(date, 1)}/`}
              aria-label={t("log.next")}
              className="underline aria-disabled:opacity-50"
              {...locked}
            >
              {"→"}
            </Link>
          </nav>
          <Totals label={t("log.dayTotal")} totals={day.totals} />
          {day.meals.map((meal) => (
            <MealSection
              key={meal.meal_type}
              meal={meal}
              date={date}
              apply={apply}
            />
          ))}
        </>
      )}
    </Card>
  );
}
