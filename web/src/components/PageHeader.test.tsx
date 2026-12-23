import { render, screen } from "@testing-library/react";

import PageHeader from "./PageHeader";

test("shows the eyebrow, the title as the page heading, and the actions", () => {
  render(
    <PageHeader
      eyebrow="Food log"
      title="23 December"
      actions={<button>Today</button>}
    />,
  );

  expect(
    screen.getByRole("heading", { level: 1, name: "23 December" }),
  ).toBeInTheDocument();
  expect(screen.getByText("Food log")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Today" })).toBeInTheDocument();
});

test("without an eyebrow or actions it shows just the title", () => {
  render(<PageHeader title="Recipes" />);

  const header = screen
    .getByRole("heading", { name: "Recipes" })
    .closest("header")!;
  expect(header).toHaveTextContent(/^Recipes$/);
  expect(screen.queryByRole("button")).toBeNull();
});
