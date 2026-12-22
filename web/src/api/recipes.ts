import { apiFetch } from "./client";
import type { Quantity, Unit } from "./log";

/** None of the ingredients knows a value: null. */
export type Macros = {
  kcal: number | null;
  protein_g: number | null;
  carbs_g: number | null;
  fat_g: number | null;
};

/** `incomplete`: no ingredients, or one with an unknown macro. */
export type RecipeSummary = { id: number; name: string; incomplete: boolean };

/** As entered (`amount` `unit`s, or `amount` × `portion`), and its `grams`. */
export type Ingredient = {
  food_id: number;
  food_name: string;
  amount: number;
  unit: Unit;
  portion: { id: number; description: string } | null;
  grams: number;
};

export type Recipe = RecipeSummary & {
  /** One person's portions the recipe yields. */
  servings: number;
  notes: string;
  deleted: boolean;
  ingredients: Ingredient[];
  total: Macros;
  per_serving: Macros;
};

/** Saving replaces the whole recipe, its ingredients included. */
export type RecipeDraft = {
  name: string;
  servings: number;
  notes: string;
  ingredients: ({ food_id: number } & Quantity)[];
};

export function searchRecipes(query = "", incomplete = false) {
  const params = new URLSearchParams({ q: query });
  if (incomplete) params.set("incomplete", "true");
  return apiFetch(`/recipes?${params}`);
}

export const getRecipe = (id: number) => apiFetch(`/recipes/${id}`);

export const createRecipe = (body: RecipeDraft) =>
  apiFetch("/recipes", { method: "POST", body });

export const updateRecipe = (id: number, body: RecipeDraft) =>
  apiFetch(`/recipes/${id}`, { method: "PATCH", body });

export const deleteRecipe = (id: number) =>
  apiFetch(`/recipes/${id}`, { method: "DELETE" });
