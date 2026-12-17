import { stubApi } from "../test-utils";
import { getPlanDefaults, updatePlanDefaults } from "./planDefaults";

afterEach(() => vi.unstubAllGlobals());

const URL = "/api/v1/households/7/plan-defaults";

test("reads the household's defaults", async () => {
  const fetch = stubApi();

  await getPlanDefaults(7);

  expect(fetch).toHaveBeenCalledWith(
    URL,
    expect.objectContaining({ method: "GET" }),
  );
});

test("patches them", async () => {
  const fetch = stubApi();
  const body = { start_weekday: 0, length_days: 3, meal_types: [] };

  await updatePlanDefaults(7, body);

  expect(fetch).toHaveBeenCalledWith(
    URL,
    expect.objectContaining({ method: "PATCH", body: JSON.stringify(body) }),
  );
});

test("a failure status is returned to the caller", async () => {
  stubApi({ "/households/7/plan-defaults": [[404, { detail: "Not Found" }]] });

  expect(await getPlanDefaults(7)).toEqual({
    status: 404,
    data: { detail: "Not Found" },
  });
});
