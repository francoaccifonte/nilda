import { stubApi } from "../test-utils";
import {
  createRecipe,
  deleteRecipe,
  getRecipe,
  searchRecipes,
  updateRecipe,
} from "./recipes";

afterEach(() => vi.unstubAllGlobals());

const DRAFT = {
  name: "Tarta",
  servings: 2,
  notes: "",
  ingredients: [
    { food_id: 1, amount: 200, unit: "g" as const, portion_id: null },
  ],
};

test("searches with the query, and the incomplete filter when asked", async () => {
  const fetch = stubApi();

  await searchRecipes("tarta de jamón");
  await searchRecipes("", true);

  expect(fetch.mock.calls.map(([url]) => url)).toEqual([
    "/api/v1/recipes?q=tarta+de+jam%C3%B3n",
    "/api/v1/recipes?q=&incomplete=true",
  ]);
});

test("reads one recipe", async () => {
  const fetch = stubApi();

  await getRecipe(4);

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/recipes/4",
    expect.objectContaining({ method: "GET" }),
  );
});

test("creates, updates and deletes", async () => {
  const fetch = stubApi();

  await createRecipe(DRAFT);
  await updateRecipe(4, DRAFT);
  await deleteRecipe(4);

  expect(fetch.mock.calls.map(([url, init]) => [url, init?.method])).toEqual([
    ["/api/v1/recipes", "POST"],
    ["/api/v1/recipes/4", "PATCH"],
    ["/api/v1/recipes/4", "DELETE"],
  ]);
  expect(JSON.parse(fetch.mock.calls[0][1]!.body as string)).toEqual(DRAFT);
});
