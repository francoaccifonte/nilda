import { render, screen } from "@testing-library/react";

import HomePage from "./HomePage";

test("renders the home heading", () => {
  render(<HomePage />);

  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
    "Plan your household's meals",
  );
});
