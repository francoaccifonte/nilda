import { stubApi } from "../test-utils";
import {
  clearPlannedMeal,
  getCurrentWindow,
  listPlannedMeals,
  saveLeftovers,
  savePlannedMeal,
} from "./plannedMeals";

afterEach(() => vi.unstubAllGlobals());

test("lists the meals of a range", async () => {
  const fetch = stubApi();

  await listPlannedMeals("2026-12-27", "2027-01-02");

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/planned-meals?from=2026-12-27&to=2027-01-02",
    expect.objectContaining({ method: "GET" }),
  );
});

test("saves a slot with PUT", async () => {
  const fetch = stubApi();
  const body = { recipe_id: 4, note: "", people: 3 };

  await savePlannedMeal("2027-01-01", "dinner", body);

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/planned-meals/2027-01-01/dinner",
    expect.objectContaining({ method: "PUT", body: JSON.stringify(body) }),
  );
});

test("replaces a meal's leftovers with PUT", async () => {
  const fetch = stubApi();
  const targets = [
    { date: "2027-01-02", meal_type: "lunch" as const, people: 2 },
  ];

  await saveLeftovers("2027-01-01", "dinner", targets);

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/planned-meals/2027-01-01/dinner/leftovers",
    expect.objectContaining({
      method: "PUT",
      body: JSON.stringify({ targets }),
    }),
  );
});

test("clears a slot with DELETE", async () => {
  const fetch = stubApi();

  await clearPlannedMeal("2027-01-01", "lunch");

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/planned-meals/2027-01-01/lunch",
    expect.objectContaining({ method: "DELETE" }),
  );
});

test("reads the current window", async () => {
  const fetch = stubApi();

  await getCurrentWindow();

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/planned-meals/current-window",
    expect.objectContaining({ method: "GET" }),
  );
});
