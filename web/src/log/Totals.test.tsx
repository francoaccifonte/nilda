import { render, screen } from "@testing-library/react";

import Totals from "./Totals";

test("shows energy and macros, labelled", () => {
  render(
    <Totals
      label="Day total"
      totals={{
        kcal: 507.5,
        protein_g: 51.91,
        carbs_g: 56.34,
        fat_g: 5.915,
        incomplete: false,
      }}
    />,
  );

  expect(screen.getByText("Day total")).toBeInTheDocument();
  expect(screen.getByText("507.5 kcal")).toBeInTheDocument();
  expect(screen.getByText("Protein 51.9 g")).toBeInTheDocument();
  expect(screen.getByText("Carbs 56.3 g")).toBeInTheDocument();
  expect(screen.getByText("Fat 5.9 g")).toBeInTheDocument();
  expect(screen.queryByText("Incomplete")).toBeNull();
});

test("an unknown value shows as unknown, never 0, and marks it incomplete", () => {
  render(
    <Totals
      totals={{
        kcal: null,
        protein_g: 1,
        carbs_g: 0,
        fat_g: null,
        incomplete: true,
      }}
    />,
  );

  expect(screen.getByText("— kcal")).toBeInTheDocument();
  expect(screen.getByText("Fat — g")).toBeInTheDocument();
  expect(screen.getByText("Carbs 0 g")).toBeInTheDocument();
  expect(screen.getByText("Incomplete")).toBeInTheDocument();
});
