import type { LogLine, Quantity, Unit } from "../api/log";

const PORTION = "portion:";

/** The unit picker's value for a line: "g", "kg" or "portion:<id>". */
export function choiceOf(line: Pick<LogLine, "unit" | "portion">): string {
  return line.portion ? `${PORTION}${line.portion.id}` : line.unit;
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
