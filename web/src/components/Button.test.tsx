import { fireEvent, render, screen } from "@testing-library/react";

import Button from "./Button";

test("is a non-submitting button that handles clicks", () => {
  const onClick = vi.fn();
  render(<Button onClick={onClick}>Go</Button>);

  const button = screen.getByRole("button", { name: "Go" });
  fireEvent.click(button);

  expect(button).toHaveAttribute("type", "button");
  expect(onClick).toHaveBeenCalledOnce();
});

test("an add action shows a + that isn't part of its name", () => {
  render(<Button variant="add">Add ingredient</Button>);

  const button = screen.getByRole("button", { name: "Add ingredient" });
  expect(button).toHaveTextContent("+ Add ingredient");
});

test("other variants show no +", () => {
  render(<Button variant="secondary">Cancel</Button>);

  expect(screen.getByRole("button", { name: "Cancel" })).toHaveTextContent(
    /^Cancel$/,
  );
});

test("a disabled button ignores clicks", () => {
  const onClick = vi.fn();
  render(
    <Button disabled onClick={onClick}>
      Go
    </Button>,
  );

  fireEvent.click(screen.getByRole("button", { name: "Go" }));

  expect(onClick).not.toHaveBeenCalled();
});
