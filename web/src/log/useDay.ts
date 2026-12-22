import { useCallback, useEffect, useState } from "react";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { getDay, type Day } from "../api/log";
import { useAuth } from "../auth/context";

type Response = Awaited<ReturnType<typeof getDay>>;

/** Shows the day a log request answers with; true when it did. */
export type Apply = (request: Promise<Response>) => Promise<boolean>;

/**
 * Loads the log of `date`; `apply` replaces it with a mutation's answer.
 * `pending` is true while a mutation is in flight.
 */
export function useDay(date: string) {
  const { setMe } = useAuth();
  const [day, setDay] = useState<Day | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [inFlight, setInFlight] = useState(0);

  const show = useCallback(
    ({ status, data }: Response) => {
      if (status === 401) setMe(null);
      else if (status !== 200) setError(errorDetail(data));
      else {
        setError(null);
        setDay(data as Day);
        return true;
      }
      return false;
    },
    [setMe],
  );

  const apply = useCallback<Apply>(
    (request) => {
      setInFlight((n) => n + 1);
      return request
        .then(show, () => {
          setError(GENERIC_ERROR);
          return false;
        })
        .finally(() => setInFlight((n) => n - 1));
    },
    [show],
  );

  useEffect(() => {
    let current = true;
    getDay(date)
      .then((response) => current && show(response))
      .catch(() => current && setError(GENERIC_ERROR));
    return () => {
      current = false;
    };
  }, [date, show]);

  // Until the new date loads, the previous one isn't shown under its URL.
  return {
    day: day?.date === date ? day : null,
    error,
    apply,
    pending: inFlight > 0,
  };
}
