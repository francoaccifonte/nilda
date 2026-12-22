import { fireEvent, render, screen } from "@testing-library/react";

import Dialog from "./Dialog";

test("shows its title and content outside the form that opened it", () => {
  render(
    <form aria-label="Outer">
      <Dialog title="New recipe" onClose={vi.fn()}>
        <p>Content</p>
      </Dialog>
    </form>,
  );

  const dialog = screen.getByRole("dialog", { name: "New recipe" });
  expect(dialog).toHaveAttribute("open");
  expect(dialog).toHaveTextContent("Content");
  expect(screen.getByRole("form", { name: "Outer" })).not.toContainElement(
    dialog,
  );
});

test("closing it, as Escape does, tells its owner", () => {
  const onClose = vi.fn();
  render(
    <Dialog title="New recipe" onClose={onClose}>
      <p>Content</p>
    </Dialog>,
  );

  fireEvent(screen.getByRole("dialog"), new Event("close"));

  expect(onClose).toHaveBeenCalled();
});

test("it's gone once it's no longer rendered", () => {
  const { rerender } = render(
    <Dialog title="New recipe" onClose={vi.fn()}>
      <p>Content</p>
    </Dialog>,
  );

  rerender(<></>);

  expect(screen.queryByRole("dialog")).toBeNull();
});
