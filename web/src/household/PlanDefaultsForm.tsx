import type { FormEvent } from "react";
import { useTranslation } from "react-i18next";

import { MEAL_TYPES } from "../api/planDefaults";
import Button from "../components/Button";
import Card from "../components/Card";
import CheckboxGroup from "../components/CheckboxGroup";
import SelectField from "../components/SelectField";
import TextField from "../components/TextField";
import { usePlanDefaults } from "./usePlanDefaults";

const WEEKDAYS = ["0", "1", "2", "3", "4", "5", "6"] as const;

export default function PlanDefaultsForm({
  householdId,
}: {
  householdId: number;
}) {
  const { t } = useTranslation();
  const { defaults, change, save, error, saved, pending } =
    usePlanDefaults(householdId);

  function submit(event: FormEvent) {
    event.preventDefault();
    void save(defaults!);
  }

  return (
    <Card title={t("planDefaults.title")}>
      {defaults && (
        <form onSubmit={submit}>
          <SelectField
            label={t("planDefaults.startWeekday")}
            options={WEEKDAYS.map((day) => ({
              value: day,
              label: t(`planDefaults.weekdays.${day}`),
            }))}
            value={defaults.start_weekday}
            onChange={(event) =>
              change({ start_weekday: Number(event.target.value) })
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
              change({ length_days: Number(event.target.value) })
            }
          />
          <CheckboxGroup
            legend={t("planDefaults.mealTypes")}
            options={MEAL_TYPES.map((value) => ({
              value,
              label: t(`planDefaults.mealType.${value}`),
            }))}
            selected={defaults.meal_types}
            onChange={(meal_types) => change({ meal_types })}
          />
          <Button
            type="submit"
            disabled={pending || defaults.meal_types.length === 0}
          >
            {t("planDefaults.save")}
          </Button>
          {saved && (
            <p role="status" className="mt-3">
              {t("planDefaults.saved")}
            </p>
          )}
        </form>
      )}
      {error && (
        <p role="alert" className="mt-3 text-red-700">
          {error}
        </p>
      )}
    </Card>
  );
}
