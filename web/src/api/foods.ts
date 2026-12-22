import { apiFetch } from "./client";

export const NUTRIENTS = [
  "kcal",
  "protein_g",
  "carbs_g",
  "fat_g",
  "fiber_g",
  "sugar_g",
  "sat_fat_g",
  "sodium_mg",
] as const;

export type Nutrient = (typeof NUTRIENTS)[number];

export type FoodSummary = { id: number; name: string };

/** A named measure of a food ("1 large", "1 cup") and what it weighs. */
export type Portion = { id: number; description: string; grams: number };

/** Nutrients are per 100 g; null means unknown. */
export type Food = FoodSummary & {
  source: string;
  portions: Portion[];
} & Record<Nutrient, number | null>;

export const searchFoods = (query: string) =>
  apiFetch(`/foods?q=${encodeURIComponent(query)}`);

export const getFood = (id: number) => apiFetch(`/foods/${id}`);

/** A package label: the nutrients are per `grams` g. */
export type FoodLabel = { name: string; grams: number } & Record<
  Nutrient,
  number | null
>;

export const createFood = (body: FoodLabel) =>
  apiFetch("/foods", { method: "POST", body });

export const updateFood = (id: number, body: FoodLabel) =>
  apiFetch(`/foods/${id}`, { method: "PATCH", body });
