import { useCallback, useEffect, useState } from "react";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import {
  getCurrentWindow,
  listPlannedMeals,
  type CurrentWindow,
  type PlanRange,
} from "../api/plannedMeals";
import { useAuth } from "../auth/context";

/**
 * The current window, and the meals and day macros of `from`…`to` (null
 * until loaded, or without a range). `reload` reads the range again.
 */
export function usePlanRange(from: string, to: string) {
  const { setMe } = useAuth();
  const [proposal, setProposal] = useState<CurrentWindow | null>(null);
  const [proposalError, setProposalError] = useState<string | null>(null);
  // The plan of a range, or why it didn't load.
  const [loaded, setLoaded] = useState<{
    range: string;
    plan?: PlanRange;
    error?: string;
  }>();
  const [reads, setReads] = useState(0);
  const range = `${from}/${to}`;

  const read = useCallback(
    <T>(
      request: ReturnType<typeof getCurrentWindow>,
      ok: (data: T) => void,
      fail: (error: string) => void,
    ) =>
      request
        .then(({ status, data }) => {
          if (status === 401) setMe(null);
          else if (status !== 200) fail(errorDetail(data));
          else ok(data as T);
        })
        .catch(() => fail(GENERIC_ERROR)),
    [setMe],
  );

  useEffect(() => {
    void read<CurrentWindow>(getCurrentWindow(), setProposal, setProposalError);
  }, [read]);

  useEffect(() => {
    if (!from || !to) return;
    const range = `${from}/${to}`;
    void read<PlanRange>(
      listPlannedMeals(from, to),
      (plan) => setLoaded({ range, plan }),
      (error) => setLoaded({ range, error }),
    );
  }, [from, to, read, reads]);

  const current = loaded?.range === range ? loaded : undefined;
  return {
    proposal,
    plan: current?.plan ?? null,
    error: proposalError ?? current?.error,
    reload: useCallback(() => setReads((count) => count + 1), []),
  };
}
