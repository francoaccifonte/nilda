import { render, screen, within } from "@testing-library/react";

import Totals from "./Totals";

function figure(name: string) {
  return screen.getByText(name).closest("div")!;
}

test("shows energy and macros as figures, named by the label", () => {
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

  const total = screen.getByRole("region", { name: "Day total" });
  expect(within(total).getByText("Energy").closest("div")).toHaveTextContent(
    "Energy507.5kcal",
  );
  expect(figure("Protein")).toHaveTextContent("Protein51.9g");
  expect(figure("Carbs")).toHaveTextContent("Carbs56.3g");
  expect(figure("Fat")).toHaveTextContent("Fat5.9g");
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

  expect(figure("Energy")).toHaveTextContent("Energy—kcalIncomplete");
  expect(figure("Fat")).toHaveTextContent("Fat—g");
  expect(figure("Carbs")).toHaveTextContent("Carbs0g");
  expect(screen.getByText("Incomplete")).toHaveClass("text-accent");
});
