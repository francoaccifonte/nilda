import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { getFood, NUTRIENTS, type Food } from "../api/foods";
import { useAuth } from "../auth/context";
import Card from "../components/Card";

export default function FoodPage() {
  const { t, i18n } = useTranslation();
  const { id } = useParams();
  const { setMe } = useAuth();
  const [food, setFood] = useState<Food | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let current = true;
    getFood(Number(id))
      .then(({ status, data }) => {
        if (!current) return;
        if (status === 401) return setMe(null);
        if (status !== 200) return setError(errorDetail(data));
        setFood(data as Food);
      })
      .catch(() => current && setError(GENERIC_ERROR));
    return () => {
      current = false;
    };
  }, [id, setMe]);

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
        <p role="alert" className="mb-3 text-red-700">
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
            <tr key={nutrient} className="border-b border-gray-200">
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
      {back}
    </Card>
  );
}
