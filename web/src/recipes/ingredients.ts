import type { FoodSummary } from "../api/foods";
import type { Ingredient, RecipeDraft } from "../api/recipes";
import { choiceOf, readQuantity } from "../log/quantity";

/** An ingredient row of the form; `amount` and `unit` are where it starts. */
export type Row = {
  key: number;
  food: FoodSummary | null;
  amount?: number;
  unit?: string;
};

export function rowOf(key: number, ingredient: Ingredient): Row {
  return {
    key,
    food: { id: ingredient.food_id, name: ingredient.food_name },
    amount: ingredient.amount,
    unit: choiceOf(ingredient),
  };
}

/**
 * The rows' quantities, read from the form's `amount` and `unit` fields,
 * which come in the rows' order.
 */
export function readIngredients(
  fields: FormData,
  rows: Row[],
): RecipeDraft["ingredients"] {
  const amounts = fields.getAll("amount");
  const units = fields.getAll("unit");
  return rows.map((row, index) => {
    const one = new FormData();
    one.set("amount", amounts[index]);
    one.set("unit", units[index]);
    return { food_id: row.food!.id, ...readQuantity(one) };
  });
}
