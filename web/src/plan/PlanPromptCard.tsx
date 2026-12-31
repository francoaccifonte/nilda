import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { getCurrentWindow, type CurrentWindow } from "../api/plannedMeals";
import { useAuth } from "../auth/context";
import Card from "../components/Card";

/** Proposes planning the current window while it has empty slots. */
export default function PlanPromptCard() {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const [proposal, setProposal] = useState<CurrentWindow | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let current = true;
    getCurrentWindow()
      .then(({ status, data }) => {
        if (!current) return;
        if (status === 401) setMe(null);
        else if (status !== 200) setError(errorDetail(data));
        else setProposal(data as CurrentWindow);
      })
      .catch(() => current && setError(GENERIC_ERROR));
    return () => {
      current = false;
    };
  }, [setMe]);

  if (error)
    return (
      <p role="alert" className="mt-3 text-accent">
        {error}
      </p>
    );
  if (!proposal || proposal.empty === 0) return null;
  const range = new URLSearchParams({ from: proposal.from, to: proposal.to });
  return (
    <Card title={t("plan.prompt")}>
      <p className="mb-3">{t("plan.emptySlots", { count: proposal.empty })}</p>
      <Link
        to={`/plan/?${range}`}
        className="font-semibold text-accent hover:underline"
      >
        {t("plan.start")}
      </Link>
    </Card>
  );
}
