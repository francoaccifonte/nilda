import { render, screen } from "@testing-library/react";

import DayMacros from "./DayMacros";

const DAY = {
  date: "2027-01-01",
  kcal: 1234.4,
  protein_g: 50.2,
  carbs_g: null,
  fat_g: 30,
  incomplete: false,
};

test("shows a day's macros per person, unknown ones as unknown", () => {
  render(<DayMacros day={DAY} />);

  expect(screen.getByRole("region", { name: "Per person" })).toHaveTextContent(
    "Per personEnergy1,234 kcalProtein50 gCarbs—Fat30 g",
  );
});

test("marks an incomplete day", () => {
  render(<DayMacros day={{ ...DAY, incomplete: true }} />);

  expect(screen.getByText("Incomplete")).toBeInTheDocument();
});

test("a complete day has no mark", () => {
  render(<DayMacros day={DAY} />);

  expect(screen.queryByText("Incomplete")).toBeNull();
});
