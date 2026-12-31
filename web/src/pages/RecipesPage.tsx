import { useEffect, useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";
import { Link, useSearchParams } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { searchRecipes, type RecipeSummary } from "../api/recipes";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import PageHeader from "../components/PageHeader";
import TextField from "../components/TextField";
import RecipeIndex from "../recipes/RecipeIndex";

export default function RecipesPage() {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  // The filters live in the URL, so going back to the list keeps them.
  const [params, setParams] = useSearchParams();
  const query = params.get("q")?.trim() ?? "";
  const incomplete = params.has("incomplete");
  const [recipes, setRecipes] = useState<RecipeSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  // The household's count, not the filtered one: an unfiltered list gives it.
  const [total, setTotal] = useState<number | null>(null);
  const filtered = Boolean(query) || incomplete;

  useEffect(() => {
    let current = true;
    searchRecipes(query, incomplete)
      .then(({ status, data }) => {
        if (!current) return;
        if (status === 401) return setMe(null);
        if (status !== 200) return setError(errorDetail(data));
        setError(null);
        setRecipes(data as RecipeSummary[]);
        if (!filtered) setTotal((data as RecipeSummary[]).length);
      })
      .catch(() => current && setError(GENERIC_ERROR));
    return () => {
      current = false;
    };
  }, [query, incomplete, filtered, setMe]);

  useEffect(() => {
    if (total !== null || !filtered) return;
    let current = true;
    searchRecipes("", false)
      .then(({ status, data }) => {
        if (current && status === 200)
          setTotal((data as RecipeSummary[]).length);
      })
      .catch(() => {});
    return () => {
      current = false;
    };
  }, [total, filtered]);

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
    <>
      <PageHeader
        eyebrow={
          total === null ? undefined : t("recipes.eyebrow", { count: total })
        }
        title={t("recipes.title")}
        actions={
          <Link
            to="/recipes/new/"
            className="inline-flex min-h-11 items-center bg-ink px-4 font-semibold text-paper"
          >
            {t("recipes.new")}
          </Link>
        }
      />
      <div className="flex flex-wrap items-end gap-x-8 border-b border-rule pt-5 pb-2">
        <form role="search" onSubmit={search} className="flex-1 basis-80">
          <TextField
            label={t("recipes.search")}
            name="q"
            type="search"
            placeholder={t("recipes.searchPlaceholder")}
            defaultValue={query}
            action={
              <Button type="submit" variant="secondary">
                {t("recipes.searchButton")}
              </Button>
            }
          />
        </form>
        <label className="mb-3 flex min-h-11 items-center gap-2">
          <input
            type="checkbox"
            className="size-[18px] accent-accent"
            checked={incomplete}
            onChange={(event) => filter(query, event.target.checked)}
          />
          {t("recipes.incompleteOnly")}
        </label>
      </div>
      {error && (
        <p role="alert" className="mt-3 text-accent">
          {error}
        </p>
      )}
      {recipes &&
        (recipes.length ? (
          <RecipeIndex recipes={recipes} />
        ) : (
          <p className="mt-5">{t("recipes.none")}</p>
        ))}
    </>
  );
}
