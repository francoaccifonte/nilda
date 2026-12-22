import { fireEvent, render, screen } from "@testing-library/react";

import { stubApi, TOMATE } from "../test-utils";
import QuantityFields from "./QuantityFields";

afterEach(() => vi.unstubAllGlobals());

const options = () =>
  screen.getAllByRole("option").map((option) => option.textContent);

test("offers grams, kilograms, then the food's portions", async () => {
  stubApi({ "/foods/1": [[200, TOMATE]] });

  render(<QuantityFields foodId={1} />);

  expect(await screen.findByRole("option", { name: "1 cherry" })).toBeVisible();
  expect(options()).toEqual(["g", "kg", "1 cherry"]);
  expect(screen.getByLabelText("Unit")).toHaveValue("g");
  expect(screen.getByLabelText("Amount")).toHaveValue(null);
});

test("without a food it offers grams and kilograms", () => {
  stubApi();

  render(<QuantityFields foodId={null} />);

  expect(options()).toEqual(["g", "kg"]);
});

test("starts at the given amount and portion", async () => {
  stubApi({ "/foods/1": [[200, TOMATE]] });

  render(<QuantityFields foodId={1} amount={2} unit="portion:9" />);

  await screen.findByRole("option", { name: "1 cherry" });
  expect(screen.getByLabelText("Unit")).toHaveValue("portion:9");
  expect(screen.getByLabelText("Amount")).toHaveValue(2);
});

test("picks another unit", () => {
  stubApi();
  render(<QuantityFields foodId={null} />);

  fireEvent.change(screen.getByLabelText("Unit"), { target: { value: "kg" } });

  expect(screen.getByLabelText("Unit")).toHaveValue("kg");
});
