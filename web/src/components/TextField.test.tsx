import { render, screen } from "@testing-library/react";

import TextField from "./TextField";

test("labels its input and passes attributes through", () => {
  render(<TextField label="Email" type="email" required />);

  expect(screen.getByLabelText("Email")).toHaveAttribute("type", "email");
  expect(screen.getByLabelText("Email")).toBeRequired();
});
