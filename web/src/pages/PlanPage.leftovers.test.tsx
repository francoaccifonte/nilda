import { fireEvent, screen, within } from "@testing-library/react";

import {
  PIZZA_DINNER,
  renderWithAuth,
  stubApi,
  WINDOW,
  type Reply,
} from "../test-utils";
import PlanPage from "./PlanPage";

afterEach(() => vi.unstubAllGlobals());

const WEEK = "/planned-meals?from=2026-12-27&to=2027-01-02";
const plan = (meals: object[], days: object[] = []) => ({ meals, days });
const FRIDAY = {
  date: "2027-01-01",
  kcal: 800,
  protein_g: 30,
  carbs_g: 90,
  fat_g: 35,
  incomplete: true,
};

function show(path: string, replies: Record<string, Reply[]> = {}) {
  const fetch = stubApi({
    "/planned-meals/current-window": [[200, WINDOW]],
    ...replies,
  });
  renderWithAuth(<PlanPage />, { path, route: "/plan/" });
  return { fetch };
}

test("shows each day's macros per person under it", async () => {
  show("/plan/?from=2026-12-27&to=2027-01-02", {
    [WEEK]: [[200, plan([PIZZA_DINNER], [FRIDAY])]],
  });

  const friday = await screen.findByRole("region", { name: "Fri, Jan 1" });
  expect(
    within(friday).getByRole("region", { name: "Per person" }),
  ).toHaveTextContent(
    "Per personEnergy800 kcalProtein30 gCarbs90 gFat35 gIncomplete",
  );
});

test("cooking extra shows the leftovers in their slot", async () => {
  const tarta = {
    ...PIZZA_DINNER,
    food: null,
    amount: null,
    unit: null,
    grams: null,
    note: "",
    people: 2,
    recipe: { id: 4, name: "Tarta", deleted: false },
    cooked_servings: 2,
  };
  const leftovers = {
    ...tarta,
    date: "2027-01-02",
    meal_type: "lunch",
    cooked_servings: null,
    leftover_of: { date: "2027-01-01", meal_type: "dinner" },
  };
  const { fetch } = show("/plan/?from=2026-12-27&to=2027-01-02", {
    [WEEK]: [
      [200, plan([tarta])],
      [200, plan([{ ...tarta, cooked_servings: 4 }, leftovers])],
    ],
    "/planned-meals/2027-01-01/dinner/leftovers": [[200, [tarta, leftovers]]],
  });
  fireEvent.click(await screen.findByRole("button", { name: /Tarta/ }));

  fireEvent.click(screen.getByRole("checkbox", { name: "Sat, Jan 2 · Lunch" }));

  expect(await screen.findByText("4 servings cooked")).toBeInTheDocument();
  expect(screen.getByText("leftovers: Tarta")).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/planned-meals/2027-01-01/dinner/leftovers",
    expect.objectContaining({
      body: JSON.stringify({
        targets: [{ date: "2027-01-02", meal_type: "lunch" }],
      }),
    }),
  );
});
