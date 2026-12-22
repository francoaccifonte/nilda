import { apiFetch } from "./client";

export const MEAL_TYPES = ["breakfast", "lunch", "dinner", "snack"] as const;

export type MealType = (typeof MEAL_TYPES)[number];

/** Grams, kilograms, or portions of the line's food. */
export type Unit = "g" | "kg" | "portion";

/** Sums of the known values; null when no line knows it. */
export type Totals = {
  kcal: number | null;
  protein_g: number | null;
  carbs_g: number | null;
  fat_g: number | null;
  /** Some value is unknown for some line. */
  incomplete: boolean;
};

export type LogLine = {
  id: number;
  meal_type: MealType;
  /** "HH:MM:SS", or null when the time wasn't logged. */
  ate_at: string | null;
  food_id: number;
  food_name: string;
  /** As entered: `amount` `unit`s, or `amount` × `portion`. */
  amount: number;
  unit: Unit;
  portion: { id: number; description: string } | null;
  grams: number;
  totals: Totals;
};

export type Meal = { meal_type: MealType; lines: LogLine[]; totals: Totals };

export type Day = { date: string; meals: Meal[]; totals: Totals };

/** An amount and its unit; `portion_id` only for the portion unit. */
export type Quantity = {
  amount: number;
  unit: Unit;
  portion_id: number | null;
};

export type NewLine = { meal_type: MealType; food_id: number } & Quantity;

export type LineChanges = Partial<
  {
    food_id: number;
    meal_type: MealType;
    ate_at: string | null;
  } & Quantity
>;

export const getDay = (date: string) => apiFetch(`/log/${date}`);

export const addLine = (date: string, body: NewLine) =>
  apiFetch(`/log/${date}/items`, { method: "POST", body });

export const updateLine = (id: number, body: LineChanges) =>
  apiFetch(`/log/items/${id}`, { method: "PATCH", body });

export const deleteLine = (id: number) =>
  apiFetch(`/log/items/${id}`, { method: "DELETE" });
