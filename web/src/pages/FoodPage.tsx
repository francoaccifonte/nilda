import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router";

import { NUTRIENTS } from "../api/foods";
import Card from "../components/Card";
import { useFood } from "../foods/useFood";

export default function FoodPage() {
  const { t, i18n } = useTranslation();
  const { id } = useParams();
  const { food, error } = useFood(Number(id));

  const number = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 1,
  });
  const back = (
    <Link to="/foods/" className="underline">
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
    <Card title={food.name}>
      <table className="mb-4 w-full">
        <caption className="text-left font-semibold">
          {t("foods.per100g")}
        </caption>
        <tbody>
          {NUTRIENTS.map((nutrient) => (
            <tr key={nutrient} className="border-b border-rule-soft">
              <th scope="row" className="py-1 text-left font-normal">
                {t(`foods.nutrients.${nutrient}`)}
              </th>
              <td className="py-1 text-right">
                {food[nutrient] === null
                  ? t("foods.unknown")
                  : number.format(food[nutrient])}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="flex gap-3">
        {back}
        {food.source === "custom" && (
          <Link to={`/foods/${food.id}/edit/`} className="underline">
            {t("foods.edit")}
          </Link>
        )}
      </div>
    </Card>
  );
}
