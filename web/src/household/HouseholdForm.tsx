import { useCallback, useState } from "react";
import { useTranslation } from "react-i18next";

import {
  getHousehold,
  getTimeZones,
  updateHousehold,
  type Household,
} from "../api/households";
import { useAuth } from "../auth/context";
import SelectField from "../components/SelectField";
import SettingsForm from "../components/SettingsForm";
import TextField from "../components/TextField";
import { useDraft } from "../settings/useDraft";

export default function HouseholdForm({
  householdId,
  onDirtyChange,
}: {
  householdId: number;
  onDirtyChange: (dirty: boolean) => void;
}) {
  const { t } = useTranslation();
  const { me, setMe } = useAuth();
  const [timeZones, setTimeZones] = useState<string[]>([]);

  const load = useCallback(async () => {
    const zones = await getTimeZones();
    if (zones.status !== 200) return zones;
    setTimeZones(zones.data as string[]);
    return getHousehold(householdId);
  }, [householdId]);

  // The header and the household picker show the name too.
  function rename({ name }: Household) {
    const renamed = <T extends { id: number }>(household: T) =>
      household.id === householdId ? { ...household, name } : household;
    setMe({
      ...me!,
      household: renamed(me!.household!),
      households: me!.households.map(renamed),
    });
  }

  const form = useDraft<Household>({
    load,
    save: (changes) => updateHousehold(householdId, changes),
    onSaved: rename,
    onDirtyChange,
  });
  const household = form.draft;

  if (!household)
    return (
      form.error && (
        <p role="alert" className="text-red-700">
          {form.error}
        </p>
      )
    );

  return (
    <SettingsForm
      label={t("household.title")}
      {...form}
      onSave={() => void form.save()}
      onDiscard={form.discard}
    >
      <TextField
        label={t("auth.householdName")}
        value={household.name}
        onChange={(e) => form.change({ name: e.target.value })}
        maxLength={100}
        required
      />
      <SelectField
        label={t("household.timeZone")}
        options={timeZones.map((zone) => ({ value: zone, label: zone }))}
        value={household.time_zone}
        onChange={(e) => form.change({ time_zone: e.target.value })}
      />
    </SettingsForm>
  );
}
