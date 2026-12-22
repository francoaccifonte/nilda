import { useEffect, useState } from "react";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { getRecipe, type Recipe } from "../api/recipes";
import { useAuth } from "../auth/context";

/** Loads a recipe: the recipe, or the error to show instead. */
export function useRecipe(id: number) {
  const { setMe } = useAuth();
  const [recipe, setRecipe] = useState<Recipe | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let current = true;
    getRecipe(id)
      .then(({ status, data }) => {
        if (!current) return;
        if (status === 401) return setMe(null);
        if (status !== 200) return setError(errorDetail(data));
        setRecipe(data as Recipe);
      })
      .catch(() => current && setError(GENERIC_ERROR));
    return () => {
      current = false;
    };
  }, [id, setMe]);

  return { recipe, error };
}
