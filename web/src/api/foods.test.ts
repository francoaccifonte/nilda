import { stubApi } from "../test-utils";
import { getFood, searchFoods } from "./foods";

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

test("a failure status is returned to the caller", async () => {
  stubApi({ "/foods/7": [[404, { detail: "Not Found" }]] });

  expect(await getFood(7)).toEqual({
    status: 404,
    data: { detail: "Not Found" },
  });
});
