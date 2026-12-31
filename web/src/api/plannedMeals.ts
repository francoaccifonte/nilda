import { apiFetch } from "./client";
import type { MealType } from "./planDefaults";

/** Grams, kilograms, or portions of the meal's food. */
export type PlanUnit = "g" | "kg" | "portion";

/**
 * What the household eats in a slot, for `people` people: a recipe (one serving
 * each), a food with its amount per person, or only a note.
 */
export type PlannedMeal = {
  date: string;
  meal_type: MealType;
  people: number;
  recipe: { id: number; name: string; deleted: boolean } | null;
  food: { id: number; name: string } | null;
  /** Set for a food: `amount` `unit`s, or `amount` × `portion`. */
  amount: number | null;
  unit: PlanUnit | null;
  portion: { id: number; name: string } | null;
  grams: number | null;
  note: string;
  /** The source's slot, for leftovers of a meal cooked earlier. */
  leftover_of: Slot | null;
  /** A recipe meal's servings: its people plus its leftovers'. */
  cooked_servings: number | null;
};

export type Slot = { date: string; meal_type: MealType };

/** A date's macros per person; a macro is null when no meal of the day knows it. */
export type PlanDay = {
  date: string;
  kcal: number | null;
  protein_g: number | null;
  carbs_g: number | null;
  fat_g: number | null;
  /** Some meal of the day has an unknown macro. */
  incomplete: boolean;
};

export type PlanRange = { meals: PlannedMeal[]; days: PlanDay[] };

/** A slot to eat a meal's leftovers in; `people` omitted takes the source's, or keeps the leftover's. */
export type LeftoverTarget = Slot & { people?: number };

/** A recipe, a food with its quantity, or neither; `people` omitted keeps or defaults it. */
export type PlannedMealDraft = {
  recipe_id?: number;
  food_id?: number;
  amount?: number;
  unit?: PlanUnit;
  portion_id?: number | null;
  note: string;
  people?: number;
};

/** From the most recent plan start weekday, for the default length; `empty` counts its empty default slots. */
export type CurrentWindow = {
  from: string;
  to: string;
  meal_types: MealType[];
  empty: number;
};

const slot = (date: string, mealType: MealType) =>
  `/planned-meals/${date}/${mealType}`;

export const listPlannedMeals = (from: string, to: string) =>
  apiFetch(`/planned-meals?${new URLSearchParams({ from, to })}`);

export const savePlannedMeal = (
  date: string,
  mealType: MealType,
  body: PlannedMealDraft,
) => apiFetch(slot(date, mealType), { method: "PUT", body });

/** Replaces a recipe meal's leftovers; replies with the source, then its leftovers. */
export const saveLeftovers = (
  date: string,
  mealType: MealType,
  targets: LeftoverTarget[],
) =>
  apiFetch(`${slot(date, mealType)}/leftovers`, {
    method: "PUT",
    body: { targets },
  });

export const clearPlannedMeal = (date: string, mealType: MealType) =>
  apiFetch(slot(date, mealType), { method: "DELETE" });

export const getCurrentWindow = () => apiFetch("/planned-meals/current-window");
