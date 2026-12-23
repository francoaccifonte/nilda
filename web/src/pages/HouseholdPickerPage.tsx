import { useState } from "react";
import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router";

import type { Me } from "../api/auth";
import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { selectHousehold } from "../api/households";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import PageHeader from "../components/PageHeader";

export default function HouseholdPickerPage() {
  const { t } = useTranslation();
  const { me, setMe } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);

  async function select(id: number) {
    setError(null);
    try {
      const { status, data } = await selectHousehold(id);
      if (status !== 200) return setError(errorDetail(data));
      setMe(data as Me);
      void navigate("/");
    } catch {
      setError(GENERIC_ERROR);
    }
  }

  return (
    <>
      <PageHeader title={t("households.choose")} />
      <ul className="mt-2">
        {me?.households.map((household) => (
          <li key={household.id} className="border-b border-rule-soft py-2">
            <Button
              variant={
                household.id === me.household?.id ? "primary" : "secondary"
              }
              aria-current={household.id === me.household?.id}
              onClick={() => void select(household.id)}
            >
              {household.name}
            </Button>
          </li>
        ))}
      </ul>
      {error && (
        <p role="alert" className="mt-3 text-accent">
          {error}
        </p>
      )}
    </>
  );
}
