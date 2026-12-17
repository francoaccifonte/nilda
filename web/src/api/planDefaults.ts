import { apiFetch } from "./client";

export const MEAL_TYPES = ["breakfast", "lunch", "dinner", "snack"] as const;

export type MealType = (typeof MEAL_TYPES)[number];

export type PlanDefaults = {
  /** 0 = Monday … 6 = Sunday. */
  start_weekday: number;
  length_days: number;
  meal_types: MealType[];
};

const path = (householdId: number) =>
  `/households/${householdId}/plan-defaults`;

export const getPlanDefaults = (householdId: number) =>
  apiFetch(path(householdId));

export const updatePlanDefaults = (householdId: number, body: PlanDefaults) =>
  apiFetch(path(householdId), { method: "PATCH", body });
