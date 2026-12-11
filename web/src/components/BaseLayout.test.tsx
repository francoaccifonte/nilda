import { render, screen } from "@testing-library/react";

import BaseLayout from "./BaseLayout";

test("renders the header and wraps children in main", () => {
  render(
    <BaseLayout>
      <p>content</p>
    </BaseLayout>,
  );

  expect(screen.getByRole("banner")).toHaveTextContent("Nilda");
  expect(screen.getByRole("main")).toContainElement(
    screen.getByText("content"),
  );
});
