import { fireEvent, render, screen } from "@testing-library/react";

import { TOMATE } from "../test-utils";
import QuantityFields from "./QuantityFields";

const options = () =>
  screen.getAllByRole("option").map((option) => option.textContent);

test("offers grams, kilograms, then the food's portions", () => {
  render(<QuantityFields portions={TOMATE.portions} />);

  expect(options()).toEqual(["g", "kg", "1 cherry"]);
  expect(screen.getByLabelText("Unit")).toHaveValue("g");
  expect(screen.getByLabelText("Amount")).toHaveValue(null);
});

test.each([
  ["without portions", []],
  ["while portions load", null],
])("%s it offers grams and kilograms", (_, portions) => {
  render(<QuantityFields portions={portions} />);

  expect(options()).toEqual(["g", "kg"]);
});

test("starts at the given amount and portion", () => {
  render(
    <QuantityFields portions={TOMATE.portions} amount={2} unit="portion:9" />,
  );

  expect(screen.getByLabelText("Unit")).toHaveValue("portion:9");
  expect(screen.getByLabelText("Amount")).toHaveValue(2);
});

test("picks another unit", () => {
  render(<QuantityFields portions={[]} />);

  fireEvent.change(screen.getByLabelText("Unit"), { target: { value: "kg" } });

  expect(screen.getByLabelText("Unit")).toHaveValue("kg");
});

test("a recipe is counted in servings only, from 1", () => {
  render(<QuantityFields portions={[]} recipe amount={1} />);

  expect(options()).toEqual(["servings"]);
  expect(screen.getByLabelText("Unit")).toHaveValue("serving");
  expect(screen.getByLabelText("Amount")).toHaveValue(1);
});

test("says why the portions couldn't load", () => {
  render(<QuantityFields portions={[]} portionsError="Not Found" />);

  expect(screen.getByRole("alert")).toHaveTextContent("Not Found");
  expect(options()).toEqual(["g", "kg"]);
});
