import { useTranslation } from "react-i18next";

import type { PlanDay } from "../api/plannedMeals";

const FIGURES = [
  ["kcal", "log.unitKcal"],
  ["protein_g", "log.unitG"],
  ["carbs_g", "log.unitG"],
  ["fat_g", "log.unitG"],
] as const;

/** A planned day's energy and macros per person; unknown values show as unknown. */
export default function DayMacros({ day }: { day: PlanDay }) {
  const { t, i18n } = useTranslation();
  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 0,
  });

  return (
    <section
      aria-label={t("plan.perPerson")}
      className="border-t border-rule py-2 text-sm"
    >
      <h3 className="text-xs font-semibold tracking-[0.12em] text-muted uppercase">
        {t("plan.perPerson")}
      </h3>
      <dl className="grid grid-cols-[auto_1fr] gap-x-2">
        {FIGURES.map(([key, unit]) => (
          <div key={key} className="contents">
            <dt className="text-muted">{t(`log.figures.${key}`)}</dt>
            <dd className="text-right">
              {day[key] === null
                ? t("foods.unknown")
                : `${number.format(day[key])} ${t(unit)}`}
            </dd>
          </div>
        ))}
      </dl>
      {day.incomplete && (
        <p className="font-semibold text-accent">{t("log.incomplete")}</p>
      )}
    </section>
  );
}
