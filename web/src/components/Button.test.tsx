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
