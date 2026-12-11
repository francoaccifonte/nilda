import { render, screen } from "@testing-library/react";

import App from "./App";

test("renders the home page inside the base layout", () => {
  render(<App />);

  expect(screen.getByRole("main")).toContainElement(
    screen.getByRole("heading", { level: 1 }),
  );
});
