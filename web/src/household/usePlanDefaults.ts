import { useCallback, useEffect, useState } from "react";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import {
  getPlanDefaults,
  updatePlanDefaults,
  type PlanDefaults,
} from "../api/planDefaults";
import { useAuth } from "../auth/context";

/** The household's plan defaults, and how to save them. */
export function usePlanDefaults(householdId: number) {
  const { setMe } = useAuth();
  const [defaults, setDefaults] = useState<PlanDefaults | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [pending, setPending] = useState(false);

  // Resolves to whether the server answered with the defaults.
  const handle = useCallback(
    (request: ReturnType<typeof getPlanDefaults>) =>
      request.then(
        ({ status, data }) => {
          if (status === 200) setDefaults(data as PlanDefaults);
          // The session expired: RequireAuth sends the user to log in.
          else if (status === 401) setMe(null);
          else setError(errorDetail(data));
          return status === 200;
        },
        () => {
          setError(GENERIC_ERROR);
          return false;
        },
      ),
    [setMe],
  );

  useEffect(() => {
    void handle(getPlanDefaults(householdId));
  }, [handle, householdId]);

  function change(changes: Partial<PlanDefaults>) {
    setSaved(false);
    setDefaults((current) => current && { ...current, ...changes });
  }

  async function save(body: PlanDefaults) {
    setError(null);
    setSaved(false);
    setPending(true);
    setSaved(await handle(updatePlanDefaults(householdId, body)));
    setPending(false);
  }

  return { defaults, change, save, error, saved, pending };
}
