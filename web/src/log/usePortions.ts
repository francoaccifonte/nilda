import { useEffect, useState } from "react";

import { getFood, type Food, type Portion } from "../api/foods";

/** The portions of a food; none until they load, or if they can't. */
export function usePortions(foodId: number | null): Portion[] {
  const [loaded, setLoaded] = useState<{
    foodId: number;
    portions: Portion[];
  }>();

  useEffect(() => {
    if (foodId === null) return;
    let current = true;
    getFood(foodId)
      .then(({ status, data }) => {
        if (current && status === 200)
          setLoaded({ foodId, portions: (data as Food).portions });
      })
      .catch(() => {});
    return () => {
      current = false;
    };
  }, [foodId]);

  return loaded?.foodId === foodId ? loaded.portions : [];
}
