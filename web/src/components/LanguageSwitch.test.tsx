import { fireEvent, render, screen } from "@testing-library/react";

import LanguageSwitch from "./LanguageSwitch";

test("marks the given language and reports a click", () => {
  const onChange = vi.fn();
  render(<LanguageSwitch value="en" onChange={onChange} />);

  expect(screen.getByRole("button", { name: "English" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  expect(screen.getByRole("button", { name: "Español" })).toHaveAttribute(
    "aria-pressed",
    "false",
  );

  fireEvent.click(screen.getByRole("button", { name: "Español" }));

  expect(onChange).toHaveBeenCalledWith("es-AR");
});
