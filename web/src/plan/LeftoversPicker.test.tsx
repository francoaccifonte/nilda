import { fireEvent, screen, waitFor } from "@testing-library/react";

import {
  PIZZA_DINNER,
  renderWithAuth,
  stubApi,
  type Reply,
} from "../test-utils";
import LeftoversPicker, { type PlanSlot } from "./LeftoversPicker";

afterEach(() => vi.unstubAllGlobals());

const SOURCE = {
  ...PIZZA_DINNER,
  date: "2027-01-01",
  meal_type: "lunch" as const,
  food: null,
  amount: null,
  unit: null,
  grams: null,
  note: "",
  people: 2,
  recipe: { id: 4, name: "Tarta de papa", deleted: false },
  cooked_servings: 4,
};
const LEFTOVERS = {
  ...SOURCE,
  date: "2027-01-02",
  people: 2,
  cooked_servings: null,
  leftover_of: { date: "2027-01-01", meal_type: "lunch" as const },
};
const PATH = "/planned-meals/2027-01-01/lunch/leftovers";

const slot = (
  date: string,
  mealType: PlanSlot["mealType"],
  meal: PlanSlot["meal"] = null,
): PlanSlot => ({ date, mealType, label: `${date} ${mealType}`, meal });

const SLOTS = [
  slot("2026-12-31", "dinner"),
  slot("2027-01-01", "lunch", SOURCE),
  slot("2027-01-01", "dinner"),
  slot("2027-01-02", "lunch", LEFTOVERS),
  slot("2027-01-02", "dinner", PIZZA_DINNER),
];

function show(reply: Reply = [200, [SOURCE]]) {
  const fetch = stubApi({ [PATH]: [reply] });
  const onSaved = vi.fn();
  renderWithAuth(
    <LeftoversPicker source={SOURCE} slots={SLOTS} onSaved={onSaved} />,
  );
  return { fetch, onSaved };
}

const sent = (fetch: ReturnType<typeof stubApi>) =>
  JSON.parse(fetch.mock.calls.at(-1)![1]!.body as string);

test("offers the later slots that are empty or its own leftovers", () => {
  show();

  expect(
    screen
      .getAllByRole("checkbox")
      .map((box) => box.parentElement!.textContent),
  ).toEqual(["2027-01-01 dinner", "2027-01-02 lunch"]);
  expect(
    screen.getByRole("checkbox", { name: "2027-01-02 lunch" }),
  ).toBeChecked();
  expect(screen.getByLabelText("People · 2027-01-02 lunch")).toHaveValue(2);
});

test("picking a slot saves the targets, people left to the API", async () => {
  const { fetch, onSaved } = show();

  fireEvent.click(screen.getByRole("checkbox", { name: "2027-01-01 dinner" }));

  await waitFor(() => expect(onSaved).toHaveBeenCalled());
  expect(sent(fetch)).toEqual({
    targets: [
      { date: "2027-01-01", meal_type: "dinner" },
      { date: "2027-01-02", meal_type: "lunch", people: 2 },
    ],
  });
});

test("unpicking the last slot removes the leftovers", async () => {
  const { fetch } = show();

  fireEvent.click(screen.getByRole("checkbox", { name: "2027-01-02 lunch" }));

  await waitFor(() => expect(sent(fetch)).toEqual({ targets: [] }));
});

test("changed people save on leaving the field", async () => {
  const { fetch, onSaved } = show();
  const people = screen.getByLabelText("People · 2027-01-02 lunch");

  fireEvent.change(people, { target: { value: "3" } });
  fireEvent.blur(people);

  await waitFor(() => expect(onSaved).toHaveBeenCalled());
  expect(sent(fetch)).toEqual({
    targets: [{ date: "2027-01-02", meal_type: "lunch", people: 3 }],
  });
});

test("unchanged people save nothing", () => {
  const { fetch } = show();

  fireEvent.blur(screen.getByLabelText("People · 2027-01-02 lunch"));

  expect(fetch).not.toHaveBeenCalled();
});

test("shows the API's error as is", async () => {
  const { onSaved } = show([422, { detail: "The slot already has a meal" }]);

  fireEvent.click(screen.getByRole("checkbox", { name: "2027-01-01 dinner" }));

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "The slot already has a meal",
  );
  expect(onSaved).not.toHaveBeenCalled();
});

test("shows a generic error when offline", async () => {
  show("offline");

  fireEvent.click(screen.getByRole("checkbox", { name: "2027-01-01 dinner" }));

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("without later free slots it shows nothing", () => {
  stubApi();
  renderWithAuth(
    <LeftoversPicker
      source={SOURCE}
      slots={SLOTS.slice(0, 2)}
      onSaved={vi.fn()}
    />,
  );

  expect(screen.queryByRole("form")).toBeNull();
});
