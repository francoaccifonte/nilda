import { useTranslation } from "react-i18next";

import type { Totals as TotalsType } from "../api/log";

/** Energy and macros; unknown values show as unknown, never as 0. */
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
  const value = (v: number | null) =>
    v === null ? t("foods.unknown") : number.format(v);

  return (
    <p className="flex flex-wrap gap-x-3 text-sm text-gray-700">
      {label && <span className="font-semibold">{label}</span>}
      <span>{t("log.kcal", { value: value(totals.kcal) })}</span>
      <span>{t("log.protein", { value: value(totals.protein_g) })}</span>
      <span>{t("log.carbs", { value: value(totals.carbs_g) })}</span>
      <span>{t("log.fat", { value: value(totals.fat_g) })}</span>
      {totals.incomplete && (
        <span className="font-semibold text-amber-700">
          {t("log.incomplete")}
        </span>
      )}
    </p>
  );
}
