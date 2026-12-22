import type { TFunction } from "i18next";

import type { LogLine, Quantity, Unit } from "../api/log";

const PORTION = "portion:";

/** The unit picker's value for a line: "g", "kg" or "portion:<id>". */
export function choiceOf(line: Pick<LogLine, "unit" | "portion">): string {
  return line.portion ? `${PORTION}${line.portion.id}` : line.unit;
}

/** What was entered in portions or kilograms ("2 × 1 large", "0.5 kg"); null for grams. */
export function enteredLabel(
  t: TFunction,
  amount: string,
  unit: string,
  portion: { description: string } | null,
): string | null {
  if (portion)
    return t("log.portions", { value: amount, portion: portion.description });
  return unit === "kg" ? t("log.kilograms", { value: amount }) : null;
}

/** The quantity in a form's `amount` and `unit` fields. */
export function readQuantity(fields: FormData): Quantity {
  const amount = Number(fields.get("amount"));
  const choice = fields.get("unit") as string;
  if (choice.startsWith(PORTION))
    return {
      amount,
      unit: "portion",
      portion_id: Number(choice.slice(PORTION.length)),
    };
  return { amount, unit: choice as Unit, portion_id: null };
}
