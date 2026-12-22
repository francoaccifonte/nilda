import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { searchFoods, type FoodSummary } from "../api/foods";
import { searchRecipes, type RecipeSummary } from "../api/recipes";
import type { Picked } from "./FoodCombobox";

type Reply = { status: number; data: unknown };

const found = <T>({ status, data }: Reply) =>
  status === 200 ? (data as T[]) : [];

/**
 * The foods matching `q`, after the household's recipes when `withRecipes`; what
 * did load, with the error to show when a search failed. Never rejects.
 */
export async function searchPicks(
  q: string,
  withRecipes: boolean,
): Promise<{ picks: Picked[]; error: string | null; unauthorized: boolean }> {
  const none: Reply = { status: 200, data: [] };
  try {
    const [recipes, foods] = await Promise.all([
      withRecipes ? searchRecipes(q) : Promise.resolve(none),
      searchFoods(q),
    ]);
    const failed = [recipes, foods].find((r) => r.status !== 200);
    const picks = [
      ...found<RecipeSummary>(recipes).map(({ id, name }) => ({
        id,
        name,
        recipe: true,
      })),
      ...found<FoodSummary>(foods),
    ];
    return {
      picks,
      error: failed ? errorDetail(failed.data) : null,
      unauthorized: failed?.status === 401,
    };
  } catch {
    return { picks: [], error: GENERIC_ERROR, unauthorized: false };
  }
}
