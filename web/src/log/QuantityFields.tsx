import { useState } from "react";
import { useTranslation } from "react-i18next";

import SelectField from "../components/SelectField";
import type { Portion } from "../api/foods";
import TextField from "../components/TextField";

/**
 * The `amount` field, then its `unit`: g, kg or one of the food's portions, or
 * servings of a recipe. Give it a new key when the food changes, so a portion of
 * another food isn't kept.
 */
export default function QuantityFields({
  portions,
  recipe = false,
  amount,
  unit = recipe ? "serving" : "g",
  portionsError = null,
}: {
  /** The food's portions; null while they load. */
  portions: Portion[] | null;
  /** Why the food's portions couldn't load. */
  portionsError?: string | null;
  /** For a recipe: servings only. */
  recipe?: boolean;
  amount?: number;
  /** A picker value, as `choiceOf` gives it. */
  unit?: string;
}) {
  const { t } = useTranslation();
  const [choice, setChoice] = useState(unit);
  const options = recipe
    ? [{ value: "serving", label: t("log.unitServings") }]
    : [
        { value: "g", label: t("log.unitG") },
        { value: "kg", label: t("log.unitKg") },
        ...(portions ?? []).map((p) => ({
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
        {portionsError && (
          <p role="alert" className="mb-3 text-red-700">
            {portionsError}
          </p>
        )}
      </div>
    </>
  );
}
