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
};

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

export const clearPlannedMeal = (date: string, mealType: MealType) =>
  apiFetch(slot(date, mealType), { method: "DELETE" });

export const getCurrentWindow = () => apiFetch("/planned-meals/current-window");
