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

function show(path: string, replies: Record<string, Reply[]> = {}) {
  const fetch = stubApi({
    "/planned-meals/current-window": [[200, WINDOW]],
    [WEEK]: [[200, plan([PIZZA_DINNER])]],
    ...replies,
  });
  const auth = renderWithAuth(<PlanPage />, { path, route: "/plan/" });
  return { fetch, ...auth };
}

const days = () =>
  screen.getAllByRole("heading", { level: 2 }).map((day) => day.textContent);

test("opens the current window without a range", async () => {
  show("/plan/");

  expect(await screen.findByText("Ana's birthday")).toBeInTheDocument();
  expect(screen.getByLabelText("From")).toHaveValue("2026-12-27");
  expect(screen.getByLabelText("To")).toHaveValue("2027-01-02");
  expect(days()).toHaveLength(7);
  expect(days()[0]).toBe("Sun, Dec 27");
});

test("shows the default meal types for each day, with their meals", async () => {
  show("/plan/?from=2026-12-27&to=2027-01-02");

  const friday = await screen.findByRole("region", { name: "Fri, Jan 1" });
  const slots = within(friday).getAllByRole("button");
  expect(slots.map((slot) => slot.textContent)).toEqual([
    "LunchNothing planned",
    "DinnerPizza300 gAna's birthday4 people",
  ]);
});

test("adds a row for another meal type with meals in the range", async () => {
  show("/plan/?from=2026-12-27&to=2027-01-02", {
    [WEEK]: [[200, plan([{ ...PIZZA_DINNER, meal_type: "breakfast" }])]],
  });

  const friday = await screen.findByRole("region", { name: "Fri, Jan 1" });
  expect(
    within(friday)
      .getAllByRole("button")
      .map((slot) => slot.textContent?.split(/(?=[A-Z])/)[0]),
  ).toEqual(["Breakfast", "Lunch", "Dinner"]);
});

test("moves by the range's length", async () => {
  show("/plan/?from=2027-01-01&to=2027-01-05", {
    "/planned-meals?from=2027-01-01&to=2027-01-05": [[200, plan([])]],
  });

  await screen.findByRole("region", { name: "Fri, Jan 1" });
  expect(days()).toHaveLength(5);
  expect(screen.getByRole("link", { name: "Previous days" })).toHaveAttribute(
    "href",
    "/plan/?from=2026-12-27&to=2026-12-31",
  );
  expect(screen.getByRole("link", { name: "Next days" })).toHaveAttribute(
    "href",
    "/plan/?from=2027-01-06&to=2027-01-10",
  );
});

test("editing a date loads its range", async () => {
  const { fetch } = show("/plan/?from=2026-12-27&to=2027-01-02", {
    "/planned-meals?from=2026-12-30&to=2027-01-02": [[200, plan([])]],
  });
  await screen.findByText("Ana's birthday");

  fireEvent.change(screen.getByLabelText("From"), {
    target: { value: "2026-12-30" },
  });

  await vi.waitFor(() => expect(days()).toHaveLength(4));
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/planned-meals?from=2026-12-30&to=2027-01-02",
    expect.anything(),
  );
});

test("shows a saved meal in its slot", async () => {
  show("/plan/?from=2026-12-27&to=2027-01-02", {
    "/planned-meals/2027-01-01/dinner": [
      [200, { ...PIZZA_DINNER, note: "Ana's party" }],
    ],
    [WEEK]: [
      [200, plan([PIZZA_DINNER])],
      [200, plan([{ ...PIZZA_DINNER, note: "Ana's party" }])],
    ],
  });
  fireEvent.click(
    await screen.findByRole("button", { name: /Ana's birthday/ }),
  );

  const note = screen.getByLabelText("Note");
  fireEvent.change(note, { target: { value: "Ana's party" } });
  fireEvent.blur(note);

  fireEvent.click(await screen.findByRole("button", { name: "Done" }));
  expect(
    await screen.findByRole("button", { name: /Ana's party/ }),
  ).toBeInTheDocument();
});

test("shows the API's error for a range as is", async () => {
  show("/plan/?from=2027-01-02&to=2027-01-01", {
    "/planned-meals?from=2027-01-02&to=2027-01-01": [
      [422, { detail: "to must be on or after from" }],
    ],
  });

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "to must be on or after from",
  );
  expect(screen.queryByRole("link", { name: "Next days" })).toBeNull();
});

test("shows a generic error when offline", async () => {
  show("/plan/?from=2026-12-27&to=2027-01-02", { [WEEK]: ["offline"] });

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("a lost session signs out", async () => {
  const { setMe } = show("/plan/", {
    "/planned-meals/current-window": [[401]],
  });

  await vi.waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
