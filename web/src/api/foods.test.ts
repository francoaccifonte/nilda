import { stubApi } from "../test-utils";
import { createFood, getFood, searchFoods, updateFood } from "./foods";

afterEach(() => vi.unstubAllGlobals());

test("searches with the query in the URL", async () => {
  const fetch = stubApi();

  await searchFoods("puré de tomate");

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/foods?q=pur%C3%A9%20de%20tomate",
    expect.objectContaining({ method: "GET" }),
  );
});

test("reads one food", async () => {
  const fetch = stubApi();

  await getFood(7);

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/foods/7",
    expect.objectContaining({ method: "GET" }),
  );
});

const LABEL = {
  name: "Alfajor",
  grams: 30,
  kcal: 120,
  protein_g: null,
  carbs_g: null,
  fat_g: null,
  fiber_g: null,
  sugar_g: null,
  sat_fat_g: null,
  sodium_mg: null,
};

test("creates a custom food from a label", async () => {
  const fetch = stubApi();

  await createFood(LABEL);

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/foods",
    expect.objectContaining({ method: "POST", body: JSON.stringify(LABEL) }),
  );
});

test("patches a custom food with a label", async () => {
  const fetch = stubApi();

  await updateFood(7, LABEL);

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/foods/7",
    expect.objectContaining({ method: "PATCH", body: JSON.stringify(LABEL) }),
  );
});

test("a failure status is returned to the caller", async () => {
  stubApi({ "/foods/7": [[404, { detail: "Not Found" }]] });

  expect(await getFood(7)).toEqual({
    status: 404,
    data: { detail: "Not Found" },
  });
});
