import { useEffect, useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";
import { Link, useSearchParams } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { searchFoods, type FoodSummary } from "../api/foods";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import PageHeader from "../components/PageHeader";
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
    <>
      <PageHeader
        title={t("foods.title")}
        actions={
          <Link
            to="/foods/new/"
            className="inline-flex min-h-11 items-center bg-ink px-4 font-semibold text-paper"
          >
            {t("foods.new")}
          </Link>
        }
      />
      <form
        role="search"
        onSubmit={search}
        className="border-b border-rule pt-5 pb-2"
      >
        <TextField
          label={t("foods.search")}
          name="q"
          type="search"
          placeholder={t("foods.searchPlaceholder")}
          defaultValue={query}
          action={
            <Button type="submit" variant="secondary">
              {t("foods.searchButton")}
            </Button>
          }
        />
      </form>
      {error && (
        <p role="alert" className="mt-3 text-accent">
          {error}
        </p>
      )}
      {shown &&
        (shown.length ? (
          <ul className="mt-2">
            {shown.map((food) => (
              <li key={food.id} className="border-b border-rule-soft">
                <Link
                  to={`/foods/${food.id}/`}
                  className="flex min-h-11 items-center py-2.5 hover:text-accent"
                >
                  {food.name}
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-5">{t("foods.none")}</p>
        ))}
    </>
  );
}
