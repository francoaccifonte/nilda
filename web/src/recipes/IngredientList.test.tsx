import { render, screen } from "@testing-library/react";

import { TARTA } from "../test-utils";
import IngredientList from "./IngredientList";

test("shows each food with what was entered and its grams", () => {
  render(<IngredientList ingredients={TARTA.ingredients} />);

  const [tomate, arroz] = screen.getAllByRole("listitem");
  expect(tomate).toHaveTextContent("Tomate2 × 1 cherry · 34 g");
  expect(arroz).toHaveTextContent("Arroz blanco, cocido0.2 kg · 200 g");
});

test("grams entered show once", () => {
  const ingredient = {
    ...TARTA.ingredients[1],
    amount: 150,
    unit: "g" as const,
    grams: 150,
  };

  render(<IngredientList ingredients={[ingredient]} />);

  expect(screen.getByRole("listitem")).toHaveTextContent(
    /^Arroz blanco, cocido150 g$/,
  );
});

test("says so when there are none", () => {
  render(<IngredientList ingredients={[]} />);

  expect(screen.getByText("No ingredients yet.")).toBeInTheDocument();
});
