import { fireEvent, render, screen } from "@testing-library/react";

import CheckboxGroup from "./CheckboxGroup";

const OPTIONS = [
  { value: "a", label: "Apple" },
  { value: "b", label: "Banana" },
];

function renderGroup() {
  const onChange = vi.fn();
  render(
    <CheckboxGroup
      legend="Fruit"
      options={OPTIONS}
      selected={["a"]}
      onChange={onChange}
    />,
  );
  return onChange;
}

test("groups the boxes and checks the selected ones", () => {
  renderGroup();

  expect(screen.getByRole("group", { name: "Fruit" })).toBeInTheDocument();
  expect(screen.getByRole("checkbox", { name: "Apple" })).toBeChecked();
  expect(screen.getByRole("checkbox", { name: "Banana" })).not.toBeChecked();
});

test.each([
  ["Banana", ["a", "b"]],
  ["Apple", []],
])("toggles %s", (name, expected) => {
  const onChange = renderGroup();

  fireEvent.click(screen.getByRole("checkbox", { name }));

  expect(onChange).toHaveBeenCalledWith(expected);
});
