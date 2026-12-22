import { useEffect, useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";
import { Link, useSearchParams } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { searchRecipes, type RecipeSummary } from "../api/recipes";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import Card from "../components/Card";
import TextField from "../components/TextField";

export default function RecipesPage() {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  // The filters live in the URL, so going back to the list keeps them.
  const [params, setParams] = useSearchParams();
  const query = params.get("q")?.trim() ?? "";
  const incomplete = params.has("incomplete");
  const [recipes, setRecipes] = useState<RecipeSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let current = true;
    searchRecipes(query, incomplete)
      .then(({ status, data }) => {
        if (!current) return;
        if (status === 401) return setMe(null);
        if (status !== 200) return setError(errorDetail(data));
        setError(null);
        setRecipes(data as RecipeSummary[]);
      })
      .catch(() => current && setError(GENERIC_ERROR));
    return () => {
      current = false;
    };
  }, [query, incomplete, setMe]);

  function filter(q: string, onlyIncomplete: boolean) {
    setParams({
      ...(q.trim() ? { q } : {}),
      ...(onlyIncomplete ? { incomplete: "1" } : {}),
    });
  }

  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    filter(new FormData(event.currentTarget).get("q") as string, incomplete);
  }

  return (
    <Card title={t("recipes.title")}>
      <form role="search" onSubmit={search}>
        <TextField
          label={t("recipes.search")}
          name="q"
          type="search"
          defaultValue={query}
          action={<Button type="submit">{t("recipes.searchButton")}</Button>}
        />
      </form>
      <label className="mb-3 flex items-center gap-1">
        <input
          type="checkbox"
          className="accent-brand-600"
          checked={incomplete}
          onChange={(event) => filter(query, event.target.checked)}
        />
        {t("recipes.incompleteOnly")}
      </label>
      <Link to="/recipes/new/" className="mb-3 inline-block underline">
        {t("recipes.new")}
      </Link>
      {error && (
        <p role="alert" className="text-red-700">
          {error}
        </p>
      )}
      {recipes &&
        (recipes.length ? (
          <ul className="flex flex-col gap-1">
            {recipes.map((recipe) => (
              <li key={recipe.id} className="flex gap-2">
                <Link to={`/recipes/${recipe.id}/`} className="underline">
                  {recipe.name}
                </Link>
                {recipe.incomplete && (
                  <span className="font-semibold text-amber-700">
                    {t("log.incomplete")}
                  </span>
                )}
              </li>
            ))}
          </ul>
        ) : (
          <p>{t("recipes.none")}</p>
        ))}
    </Card>
  );
}
