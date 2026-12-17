import { fireEvent, render, screen } from "@testing-library/react";

import Tabs from "./Tabs";

const TABS = [
  { id: "one", label: "One" },
  { id: "two", label: "Two" },
];

function renderTabs(lockedReason?: string) {
  const onSelect = vi.fn();
  render(
    <Tabs
      tabs={TABS}
      active="one"
      onSelect={onSelect}
      lockedReason={lockedReason}
    >
      panel
    </Tabs>,
  );
  return onSelect;
}

const tab = (name: string) => screen.getByRole("tab", { name });

test("marks the active tab, names the panel and opens another", () => {
  const onSelect = renderTabs();

  expect(tab("One")).toHaveAttribute("aria-selected", "true");
  expect(screen.getByRole("tabpanel", { name: "One" })).toHaveTextContent(
    "panel",
  );
  fireEvent.click(tab("Two"));

  expect(onSelect).toHaveBeenCalledWith("two");
  expect(screen.queryByRole("tooltip")).toBeNull();
});

test("keeps the other tabs closed and says why", () => {
  const onSelect = renderTabs("Save first");

  fireEvent.click(tab("Two"));

  expect(onSelect).not.toHaveBeenCalled();
  expect(tab("Two")).toHaveAttribute("aria-disabled", "true");
  expect(tab("Two")).toHaveAccessibleDescription("Save first");
  expect(tab("One")).toHaveAttribute("aria-disabled", "false");
});
