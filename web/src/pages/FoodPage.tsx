import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router";

import { NUTRIENTS } from "../api/foods";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
import { useFood } from "../foods/useFood";

export default function FoodPage() {
  const { t, i18n } = useTranslation();
  const { id } = useParams();
  const { food, error } = useFood(Number(id));

  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 1,
  });
  const back = (
    <Link to="/foods/" className="flex min-h-11 items-center underline">
      {t("foods.back")}
    </Link>
  );

  if (error)
    return (
      <Card>
        <p role="alert" className="mb-3 text-accent">
          {error}
        </p>
        {back}
      </Card>
    );
  if (!food) return null;

  return (
    <>
      <PageHeader
        title={food.name}
        actions={
          <>
            {back}
            {food.source === "custom" && (
              <Link
                to={`/foods/${food.id}/edit/`}
                className="flex min-h-11 items-center underline"
              >
                {t("foods.edit")}
              </Link>
            )}
          </>
        }
      />
      <Card>
        {food.portions.map((portion) => (
          <p key={portion.id} className="mb-4">
            {t("foods.portion", {
              description: portion.description,
              grams: number.format(portion.grams),
            })}
          </p>
        ))}
        <table className="w-full">
          <caption className="mb-2 text-left text-xs font-semibold tracking-[0.12em] text-muted uppercase">
            {t("foods.per100g")}
          </caption>
          <tbody>
            {NUTRIENTS.map((nutrient) => (
              <tr key={nutrient} className="border-b border-rule-soft">
                <th scope="row" className="py-2.5 text-left font-normal">
                  {t(`foods.nutrients.${nutrient}`)}
                </th>
                <td
                  className={`py-2.5 text-right ${food[nutrient] === null ? "text-accent" : ""}`}
                >
                  {food[nutrient] === null
                    ? t("foods.unknown")
                    : number.format(food[nutrient])}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </>
  );
}
