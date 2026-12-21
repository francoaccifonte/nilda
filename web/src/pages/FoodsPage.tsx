import { useEffect, useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";
import { Link, useSearchParams } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { searchFoods, type FoodSummary } from "../api/foods";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import Card from "../components/Card";
import TextField from "../components/TextField";

export default function FoodsPage() {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  // The query lives in the URL, so going back to the results keeps it.
  const [params, setParams] = useSearchParams();
  const query = params.get("q")?.trim() ?? "";
  const [results, setResults] = useState<FoodSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!query) return;
    let current = true;
    searchFoods(query)
      .then(({ status, data }) => {
        if (!current) return;
        if (status === 401) return setMe(null);
        if (status !== 200) return setError(errorDetail(data));
        setError(null);
        setResults(data as FoodSummary[]);
      })
      .catch(() => current && setError(GENERIC_ERROR));
    return () => {
      current = false;
    };
  }, [query, setMe]);

  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const q = new FormData(event.currentTarget).get("q") as string;
    setParams(q.trim() ? { q } : {});
  }

  const shown = query ? results : null;

  return (
    <Card title={t("foods.title")}>
      <form role="search" onSubmit={search}>
        <TextField
          label={t("foods.search")}
          name="q"
          type="search"
          defaultValue={query}
          action={<Button type="submit">{t("foods.searchButton")}</Button>}
        />
      </form>
      <Link to="/foods/new/" className="mb-3 inline-block underline">
        {t("foods.new")}
      </Link>
      {error && (
        <p role="alert" className="text-red-700">
          {error}
        </p>
      )}
      {shown &&
        (shown.length ? (
          <ul className="flex flex-col gap-1">
            {shown.map((food) => (
              <li key={food.id}>
                <Link to={`/foods/${food.id}/`} className="underline">
                  {food.name}
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <p>{t("foods.none")}</p>
        ))}
    </Card>
  );
}
