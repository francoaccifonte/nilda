import { useEffect, useState } from "react";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { getFood, type Food, type Portion } from "../api/foods";
import { useAuth } from "../auth/context";

/**
 * The portions of a food: null while they load; none without a food, or if they
 * can't load, with the error to show then.
 */
export function usePortions(foodId: number | null): {
  portions: Portion[] | null;
  error: string | null;
} {
  const { setMe } = useAuth();
  const [loaded, setLoaded] = useState<{
    foodId: number;
    portions: Portion[];
    error: string | null;
  }>();

  useEffect(() => {
    if (foodId === null) return;
    let current = true;
    const fail = (error: string) =>
      current && setLoaded({ foodId, portions: [], error });
    getFood(foodId)
      .then(({ status, data }) => {
        if (!current) return;
        if (status === 401) return setMe(null);
        if (status !== 200) return fail(errorDetail(data));
        setLoaded({ foodId, portions: (data as Food).portions, error: null });
      })
      .catch(() => fail(GENERIC_ERROR));
    return () => {
      current = false;
    };
  }, [foodId, setMe]);

  if (foodId === null) return { portions: [], error: null };
  return loaded?.foodId === foodId
    ? { portions: loaded.portions, error: loaded.error }
    : { portions: null, error: null };
}
