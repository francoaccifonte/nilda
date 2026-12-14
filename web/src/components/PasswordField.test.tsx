import { fireEvent, render, screen } from "@testing-library/react";

import PasswordField from "./PasswordField";

test("reveals and hides the password", () => {
  render(<PasswordField label="Password" />);
  const input = screen.getByLabelText("Password");
  expect(input).toHaveAttribute("type", "password");

  fireEvent.click(screen.getByRole("button", { name: "Show Password" }));
  expect(input).toHaveAttribute("type", "text");

  fireEvent.click(screen.getByRole("button", { name: "Hide Password" }));
  expect(input).toHaveAttribute("type", "password");
});
