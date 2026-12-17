import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import {
  getHousehold,
  getTimeZones,
  updateHousehold,
  type Household,
} from "../api/households";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import FormSection from "../components/FormSection";
import SelectField from "../components/SelectField";
import TextField from "../components/TextField";

export default function HouseholdForm({
  householdId,
}: {
  householdId: number;
}) {
  const { t } = useTranslation();
  const { setMe } = useAuth();
  const [household, setHousehold] = useState<Household | null>(null);
  const [timeZones, setTimeZones] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const [detail, zones] = await Promise.all([
          getHousehold(householdId),
          getTimeZones(),
        ]);
        // The session expired: RequireAuth sends the user to log in.
        if (detail.status === 401 || zones.status === 401) return setMe(null);
        if (detail.status !== 200) return setError(errorDetail(detail.data));
        if (zones.status !== 200) return setError(errorDetail(zones.data));
        setTimeZones(zones.data as string[]);
        setHousehold(detail.data as Household);
      } catch {
        setError(GENERIC_ERROR);
      }
    }
    void load();
  }, [householdId, setMe]);

  async function save({ name, time_zone }: Household) {
    setError(null);
    setPending(true);
    try {
      const { status, data } = await updateHousehold(householdId, {
        name,
        time_zone,
      });
      if (status === 200) return window.location.reload();
      if (status === 401) return setMe(null);
      setError(errorDetail(data));
    } catch {
      setError(GENERIC_ERROR);
    }
    setPending(false);
  }

  const alert = error && (
    <p role="alert" className="mt-3 mb-3 text-red-700">
      {error}
    </p>
  );
  if (!household) return alert;

  return (
    <FormSection
      title={t("household.title")}
      onSubmit={() => void save(household)}
    >
      <TextField
        label={t("auth.householdName")}
        value={household.name}
        onChange={(e) => setHousehold({ ...household, name: e.target.value })}
        maxLength={100}
        required
      />
      <SelectField
        label={t("household.timeZone")}
        options={timeZones.map((zone) => ({ value: zone, label: zone }))}
        value={household.time_zone}
        onChange={(e) =>
          setHousehold({ ...household, time_zone: e.target.value })
        }
      />
      {alert}
      <Button type="submit" disabled={pending}>
        {t("household.save")}
      </Button>
    </FormSection>
  );
}
