import { useEffect, useState } from "react";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { getFood, type Food } from "../api/foods";
import { useAuth } from "../auth/context";

/** Loads a food: the food, or the error to show instead. */
export function useFood(id: number) {
  const { setMe } = useAuth();
  const [food, setFood] = useState<Food | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let current = true;
    getFood(id)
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

  return { food, error };
}
