import { useEffect, useState } from "react";

import { getFood, type Food, type Portion } from "../api/foods";

/** The portions of a food: null while they load; none without a food, or if they can't load. */
export function usePortions(foodId: number | null): Portion[] | null {
  const [loaded, setLoaded] = useState<{
    foodId: number;
    portions: Portion[];
  }>();

  useEffect(() => {
    if (foodId === null) return;
    let current = true;
    getFood(foodId)
      .then(({ status, data }) => {
        if (current)
          setLoaded({
            foodId,
            portions: status === 200 ? (data as Food).portions : [],
          });
      })
      .catch(() => current && setLoaded({ foodId, portions: [] }));
    return () => {
      current = false;
    };
  }, [foodId]);

  if (foodId === null) return [];
  return loaded?.foodId === foodId ? loaded.portions : null;
}
