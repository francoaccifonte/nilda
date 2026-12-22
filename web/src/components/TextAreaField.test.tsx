import { render, screen } from "@testing-library/react";

import TextAreaField from "./TextAreaField";

test("labels its text area and passes attributes through", () => {
  render(<TextAreaField label="Notes" name="notes" defaultValue="Al horno" />);

  const field = screen.getByLabelText("Notes");
  expect(field.tagName).toBe("TEXTAREA");
  expect(field).toHaveValue("Al horno");
  expect(field).toHaveAttribute("name", "notes");
});
