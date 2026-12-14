import { fireEvent, render, screen } from "@testing-library/react";

import NewPasswordFields from "./NewPasswordFields";

const type = (label: string, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } });

test("reports and shows a mismatch until the passwords match", () => {
  const onMismatch = vi.fn();
  render(<NewPasswordFields onMismatch={onMismatch} />);

  type("Password", "correct-horse");
  expect(onMismatch).toHaveBeenLastCalledWith(true);
  expect(screen.queryByRole("alert")).toBeNull();

  type("Confirm password", "correct-hose");
  expect(onMismatch).toHaveBeenLastCalledWith(true);
  expect(screen.getByRole("alert")).toHaveTextContent("Passwords don't match.");

  type("Confirm password", "correct-horse");
  expect(onMismatch).toHaveBeenLastCalledWith(false);
  expect(screen.queryByRole("alert")).toBeNull();
});
