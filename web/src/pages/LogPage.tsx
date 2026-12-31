import type { MouseEvent } from "react";
import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router";

import PageHeader from "../components/PageHeader";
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

  const at = new Date(`${date}T00:00:00Z`);
  const format = (options: Intl.DateTimeFormatOptions) =>
    new Intl.DateTimeFormat(i18n.resolvedLanguage, {
      ...options,
      timeZone: "UTC",
    }).format(at);

  return (
    <>
      {day && (
        <PageHeader
          eyebrow={t("log.eyebrow", { weekday: format({ weekday: "long" }) })}
          title={format({ dateStyle: "long" })}
          actions={
            <nav className="flex gap-5 font-medium">
              <Link
                to={`/log/${addDays(date, -1)}/`}
                aria-label={t("log.previous")}
                className="flex min-h-11 items-center aria-disabled:opacity-50"
                {...locked}
              >
                {`← ${t("log.previousShort")}`}
              </Link>
              <Link
                to="/log/"
                className="flex min-h-11 items-center underline aria-disabled:opacity-50"
                {...locked}
              >
                {t("log.today")}
              </Link>
              <Link
                to={`/log/${addDays(date, 1)}/`}
                aria-label={t("log.next")}
                className="flex min-h-11 items-center aria-disabled:opacity-50"
                {...locked}
              >
                {`${t("log.nextShort")} →`}
              </Link>
            </nav>
          }
        />
      )}
      {error && (
        <p role="alert" className="mt-3 text-accent">
          {error}
        </p>
      )}
      {day && (
        <>
          <div className="border-b border-ink">
            <Totals label={t("log.dayTotal")} totals={day.totals} />
          </div>
          <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,340px),1fr))] gap-x-12">
            {day.meals.map((meal) => (
              <MealSection
                key={meal.meal_type}
                meal={meal}
                date={date}
                apply={apply}
              />
            ))}
          </div>
        </>
      )}
    </>
  );
}
