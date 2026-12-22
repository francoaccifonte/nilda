import { fireEvent, screen, waitFor } from "@testing-library/react";

import { stubApi, TOMATE, renderWithAuth } from "../test-utils";
import AddLineForm from "./AddLineForm";

afterEach(() => vi.unstubAllGlobals());

const ARROZ = { id: 3, name: "Arroz blanco, cocido" };

function open(applied = true) {
  const fetch = stubApi({
    "/foods?q=arroz": [[200, [ARROZ]]],
    "/foods/3": [[200, { ...TOMATE, ...ARROZ }]],
  });
  const apply = vi.fn(async () => applied);
  renderWithAuth(
    <AddLineForm date="2026-12-21" mealType="lunch" apply={apply} />,
  );
  return { fetch, apply };
}

async function pick() {
  fireEvent.change(screen.getByRole("combobox", { name: "Food" }), {
    target: { value: "arroz" },
  });
  fireEvent.click(await screen.findByRole("option", { name: ARROZ.name }));
}

async function fill(amount: string, unit = "g") {
  await pick();
  await screen.findByRole("option", { name: "1 cherry" });
  fireEvent.change(screen.getByLabelText("Amount"), {
    target: { value: amount },
  });
  fireEvent.change(screen.getByLabelText("Unit"), { target: { value: unit } });
  fireEvent.click(screen.getByRole("button", { name: "Add" }));
}

const posted = (fetch: ReturnType<typeof stubApi>) =>
  JSON.parse(
    fetch.mock.calls.find(([, init]) => init?.method === "POST")![1]!
      .body as string,
  );

test("logs the picked food's grams in the meal and empties the fields", async () => {
  const { fetch, apply } = open();
  expect(
    screen.getByRole("form", { name: "Add to Lunch" }),
  ).toBeInTheDocument();

  await fill("200");

  await waitFor(() => expect(apply).toHaveBeenCalledTimes(1));
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/log/2026-12-21/items",
    expect.objectContaining({
      method: "POST",
      body: JSON.stringify({
        meal_type: "lunch",
        food_id: 3,
        amount: 200,
        unit: "g",
        portion_id: null,
      }),
    }),
  );
  await waitFor(() =>
    expect(screen.getByRole("combobox", { name: "Food" })).toHaveValue(""),
  );
  expect(screen.getByLabelText("Amount")).toHaveValue(null);
});

test.each([
  ["kg", { amount: 2, unit: "kg", portion_id: null }],
  ["portion:9", { amount: 2, unit: "portion", portion_id: 9 }],
])("logs an amount in %s", async (unit, quantity) => {
  const { fetch, apply } = open();

  await fill("2", unit);

  await waitFor(() => expect(apply).toHaveBeenCalledTimes(1));
  expect(posted(fetch)).toEqual({
    meal_type: "lunch",
    food_id: 3,
    ...quantity,
  });
});

test("offers the picked food's portions", async () => {
  open();
  expect(screen.queryByRole("option", { name: "1 cherry" })).toBeNull();

  await pick();

  expect(
    await screen.findByRole("option", { name: "1 cherry" }),
  ).toBeInTheDocument();
});

test("adding waits for a food to be picked", () => {
  open();

  expect(screen.getByRole("button", { name: "Add" })).toBeDisabled();
});

test("adding waits for the food's portions to load", async () => {
  open();

  await pick();

  expect(screen.getByRole("button", { name: "Add" })).toBeDisabled();
  await screen.findByRole("option", { name: "1 cherry" });
  expect(screen.getByRole("button", { name: "Add" })).toBeEnabled();
});

test("a failed add keeps the fields", async () => {
  const { apply } = open(false);

  await fill("200");

  await waitFor(() => expect(apply).toHaveBeenCalled());
  expect(screen.getByRole("combobox", { name: "Food" })).toHaveValue(
    ARROZ.name,
  );
  expect(screen.getByLabelText("Amount")).toHaveValue(200);
});
