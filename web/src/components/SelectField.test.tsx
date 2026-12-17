import { fireEvent, render, screen } from "@testing-library/react";

import SelectField from "./SelectField";

test("labels its options and reports the choice", () => {
  const onChange = vi.fn();
  render(
    <SelectField
      label="Zone"
      options={["UTC", "Europe/Madrid"]}
      defaultValue="UTC"
      onChange={(event) => onChange(event.target.value)}
    />,
  );

  fireEvent.change(screen.getByLabelText("Zone"), {
    target: { value: "Europe/Madrid" },
  });

  expect(screen.getAllByRole("option")).toHaveLength(2);
  expect(onChange).toHaveBeenCalledWith("Europe/Madrid");
});

test("can be disabled", () => {
  render(<SelectField label="Zone" options={[]} disabled />);

  expect(screen.getByLabelText("Zone")).toBeDisabled();
});
