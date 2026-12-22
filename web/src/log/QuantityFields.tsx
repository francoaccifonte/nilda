import { useState } from "react";
import { useTranslation } from "react-i18next";

import SelectField from "../components/SelectField";
import TextField from "../components/TextField";
import { usePortions } from "./usePortions";

/**
 * The `amount` field, then its `unit`: g, kg or one of the food's portions.
 * Give it a new key when the food changes, so a portion of another food isn't kept.
 */
export default function QuantityFields({
  foodId,
  amount,
  unit = "g",
}: {
  foodId: number | null;
  amount?: number;
  /** A picker value, as `choiceOf` gives it. */
  unit?: string;
}) {
  const { t } = useTranslation();
  const portions = usePortions(foodId);
  const [choice, setChoice] = useState(unit);
  const options = [
    { value: "g", label: t("log.unitG") },
    { value: "kg", label: t("log.unitKg") },
    ...portions.map((p) => ({
      value: `portion:${p.id}`,
      label: p.description,
    })),
  ];

  return (
    <>
      <div className="w-24">
        <TextField
          label={t("log.quantity")}
          name="amount"
          type="number"
          step="any"
          required
          defaultValue={amount}
        />
      </div>
      <div className="min-w-0 flex-1 basis-32">
        <SelectField
          label={t("log.unit")}
          name="unit"
          value={choice}
          onChange={(event) => setChoice(event.target.value)}
          options={options}
        />
      </div>
    </>
  );
}
