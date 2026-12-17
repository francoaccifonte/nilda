import { useCallback } from "react";
import { useTranslation } from "react-i18next";

import {
  getPlanDefaults,
  MEAL_TYPES,
  updatePlanDefaults,
  type PlanDefaults,
} from "../api/planDefaults";
import CheckboxGroup from "../components/CheckboxGroup";
import SelectField from "../components/SelectField";
import SettingsForm from "../components/SettingsForm";
import TextField from "../components/TextField";
import { useDraft } from "../settings/useDraft";

const WEEKDAYS = ["0", "1", "2", "3", "4", "5", "6"] as const;

export default function PlanDefaultsForm({
  householdId,
  onDirtyChange,
}: {
  householdId: number;
  onDirtyChange: (dirty: boolean) => void;
}) {
  const { t } = useTranslation();
  const load = useCallback(() => getPlanDefaults(householdId), [householdId]);
  const form = useDraft<PlanDefaults>({
    load,
    // The API takes all three fields.
    save: (_, draft) => updatePlanDefaults(householdId, draft),
    onDirtyChange,
  });
  const defaults = form.draft;

  if (!defaults)
    return (
      form.error && (
        <p role="alert" className="text-red-700">
          {form.error}
        </p>
      )
    );

  return (
    <SettingsForm
      label={t("planDefaults.title")}
      {...form}
      invalid={defaults.meal_types.length === 0}
      onSave={() => void form.save()}
      onDiscard={form.discard}
    >
      <SelectField
        label={t("planDefaults.startWeekday")}
        options={WEEKDAYS.map((day) => ({
          value: day,
          label: t(`planDefaults.weekdays.${day}`),
        }))}
        value={defaults.start_weekday}
        onChange={(event) =>
          form.change({ start_weekday: Number(event.target.value) })
        }
      />
      <TextField
        label={t("planDefaults.lengthDays")}
        type="number"
        min={1}
        max={31}
        required
        // 0 stands for an emptied input, which `min` keeps from being sent.
        value={defaults.length_days || ""}
        onChange={(event) =>
          form.change({ length_days: Number(event.target.value) })
        }
      />
      <CheckboxGroup
        legend={t("planDefaults.mealTypes")}
        options={MEAL_TYPES.map((value) => ({
          value,
          label: t(`planDefaults.mealType.${value}`),
        }))}
        selected={defaults.meal_types}
        onChange={(meal_types) => form.change({ meal_types })}
      />
    </SettingsForm>
  );
}
