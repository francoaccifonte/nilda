import { fireEvent, render, screen, waitFor } from "@testing-library/react";

import { stubApi } from "../test-utils";
import AddLineForm from "./AddLineForm";

afterEach(() => vi.unstubAllGlobals());

const ARROZ = { id: 3, name: "Arroz blanco, cocido" };

function open(applied = true) {
  const fetch = stubApi({ "/foods?q=arroz": [[200, [ARROZ]]] });
  const apply = vi.fn(async () => applied);
  render(<AddLineForm date="2026-12-21" mealType="lunch" apply={apply} />);
  return { fetch, apply };
}

async function fill(grams: string) {
  fireEvent.change(screen.getByRole("combobox", { name: "Food" }), {
    target: { value: "arroz" },
  });
  fireEvent.click(await screen.findByRole("option", { name: ARROZ.name }));
  fireEvent.change(screen.getByLabelText("Grams"), {
    target: { value: grams },
  });
  fireEvent.click(screen.getByRole("button", { name: "Add" }));
}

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
      body: JSON.stringify({ meal_type: "lunch", food_id: 3, amount: 200 }),
    }),
  );
  await waitFor(() =>
    expect(screen.getByRole("combobox", { name: "Food" })).toHaveValue(""),
  );
  expect(screen.getByLabelText("Grams")).toHaveValue(null);
});

test("adding waits for a food to be picked", () => {
  open();

  expect(screen.getByRole("button", { name: "Add" })).toBeDisabled();
});

test("a failed add keeps the fields", async () => {
  const { apply } = open(false);

  await fill("200");

  await waitFor(() => expect(apply).toHaveBeenCalled());
  expect(screen.getByRole("combobox", { name: "Food" })).toHaveValue(
    ARROZ.name,
  );
  expect(screen.getByLabelText("Grams")).toHaveValue(200);
});
