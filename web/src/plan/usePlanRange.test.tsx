import { fireEvent, render, screen } from "@testing-library/react";
import type { ReactNode } from "react";

import { AuthContext } from "../auth/context";
import { PIZZA_DINNER, stubApi, WINDOW, type Reply } from "../test-utils";
import { usePlanRange } from "./usePlanRange";

afterEach(() => vi.unstubAllGlobals());

const setMe = vi.fn();
const RANGE = "/planned-meals?from=2027-01-01&to=2027-01-01";
const DAY = {
  date: "2027-01-01",
  kcal: 0,
  protein_g: 0,
  carbs_g: 0,
  fat_g: 0,
  incomplete: false,
};

function wrapper({ children }: { children: ReactNode }) {
  return (
    <AuthContext value={{ me: null, setMe, status: "ready", retry: vi.fn() }}>
      {children}
    </AuthContext>
  );
}

function Probe() {
  const { proposal, plan, error, reload } = usePlanRange(
    "2027-01-01",
    "2027-01-01",
  );
  return (
    <>
      <p>{proposal?.from ?? "no window"}</p>
      <p>{plan ? plan.meals.map((meal) => meal.note).join() : "no plan"}</p>
      {error && <p role="alert">{error}</p>}
      <button onClick={reload}>reload</button>
    </>
  );
}

function show(range: Reply[]) {
  const fetch = stubApi({
    "/planned-meals/current-window": [[200, WINDOW]],
    [RANGE]: range,
  });
  render(<Probe />, { wrapper });
  return fetch;
}

test("loads the window and the range", async () => {
  show([[200, { meals: [PIZZA_DINNER], days: [DAY] }]]);

  expect(await screen.findByText("Ana's birthday")).toBeInTheDocument();
  expect(screen.getByText("2026-12-27")).toBeInTheDocument();
});

test("reload reads the range again", async () => {
  show([
    [200, { meals: [PIZZA_DINNER], days: [DAY] }],
    [200, { meals: [{ ...PIZZA_DINNER, note: "Party" }], days: [DAY] }],
  ]);
  await screen.findByText("Ana's birthday");

  fireEvent.click(screen.getByRole("button", { name: "reload" }));

  expect(await screen.findByText("Party")).toBeInTheDocument();
});

test("shows the API's error as is", async () => {
  show([[422, { detail: "to must be on or after from" }]]);

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "to must be on or after from",
  );
});

test("shows a generic error when offline", async () => {
  show(["offline"]);

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("a lost session signs out", async () => {
  show([[401]]);

  await vi.waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
