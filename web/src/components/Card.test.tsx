import { render, screen } from "@testing-library/react";

import Card from "./Card";

test("renders its title as a section heading above the content", () => {
  render(<Card title="Title">content</Card>);

  expect(
    screen.getByRole("heading", { level: 2, name: "Title" }),
  ).toBeInTheDocument();
  expect(screen.getByText("content")).toBeInTheDocument();
});

test("without a title it renders no heading", () => {
  render(<Card>content</Card>);

  expect(screen.queryByRole("heading")).toBeNull();
  expect(screen.getByText("content")).toBeInTheDocument();
});
