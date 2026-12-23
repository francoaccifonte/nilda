import { useTranslation } from "react-i18next";

import type { Totals as TotalsType } from "../api/log";

const FIGURES = [
  ["kcal", "log.unitKcal"],
  ["protein_g", "log.unitG"],
  ["carbs_g", "log.unitG"],
  ["fat_g", "log.unitG"],
] as const;

/**
 * Energy and macros as big figures in four ruled columns, named `label`;
 * unknown values show as unknown, never as 0.
 */
export default function Totals({
  totals,
  label,
}: {
  totals: TotalsType;
  label?: string;
}) {
  const { t, i18n } = useTranslation();
  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 1,
  });

  return (
    <section aria-label={label} className="border-b border-ink">
      <dl className="grid grid-cols-2 sm:grid-cols-4">
        {FIGURES.map(([key, unit]) => (
          <div
            key={key}
            className="border-l border-rule py-5 pr-4 pl-4 first:border-l-0 first:pl-0 max-sm:odd:border-l-0 max-sm:odd:pl-0"
          >
            <dt className="text-xs font-semibold tracking-[0.12em] text-muted uppercase">
              {t(`log.figures.${key}`)}
            </dt>
            <dd className="mt-1.5 font-serif text-5xl leading-none tracking-[-0.02em]">
              {totals[key] === null
                ? t("foods.unknown")
                : number.format(totals[key])}
              <span className="ml-1 font-sans text-sm text-muted">
                {t(unit)}
              </span>
            </dd>
            {key === "kcal" && totals.incomplete && (
              <dd className="mt-1.5 text-[13px] font-semibold text-accent">
                {t("log.incomplete")}
              </dd>
            )}
          </div>
        ))}
      </dl>
    </section>
  );
}
