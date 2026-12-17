import { fireEvent, render, screen } from "@testing-library/react";

import SelectField from "./SelectField";

const OPTIONS = [
  { value: "a", label: "Apple" },
  { value: "b", label: "Banana" },
];

test("labels the select and reports the choice", () => {
  const onChange = vi.fn();
  render(
    <SelectField
      label="Fruit"
      options={OPTIONS}
      defaultValue="a"
      onChange={(event) => onChange(event.target.value)}
    />,
  );

  const select = screen.getByRole("combobox", { name: "Fruit" });
  expect(select).toHaveValue("a");
  fireEvent.change(select, { target: { value: "b" } });

  expect(onChange).toHaveBeenCalledWith("b");
});

test("can be disabled", () => {
  render(<SelectField label="Fruit" options={[]} disabled />);

  expect(screen.getByLabelText("Fruit")).toBeDisabled();
});
