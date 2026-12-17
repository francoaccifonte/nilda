import { fireEvent, render, screen } from "@testing-library/react";

import SettingsForm from "./SettingsForm";

function renderForm(props: object = {}) {
  const onSave = vi.fn();
  const onDiscard = vi.fn();
  render(
    <SettingsForm
      label="Household"
      dirty
      pending={false}
      saved={false}
      error={null}
      onSave={onSave}
      onDiscard={onDiscard}
      {...props}
    >
      <input aria-label="Name" />
    </SettingsForm>,
  );
  return { onSave, onDiscard };
}

const save = () => screen.getByRole("button", { name: "Save" });
const discard = () => screen.getByRole("button", { name: "Discard changes" });

test("saves without leaving the page, and discards", () => {
  const { onSave, onDiscard } = renderForm();

  const followed = fireEvent.submit(
    screen.getByRole("form", { name: "Household" }),
  );
  fireEvent.click(discard());

  expect(followed).toBe(false);
  expect(onSave).toHaveBeenCalledTimes(1);
  expect(onDiscard).toHaveBeenCalledTimes(1);
});

test("has nothing to save or discard without changes", () => {
  renderForm({ dirty: false });

  expect(save()).toBeDisabled();
  expect(discard()).toBeDisabled();
});

test("only discards invalid changes", () => {
  renderForm({ invalid: true });

  expect(save()).toBeDisabled();
  expect(discard()).toBeEnabled();
});

test("takes no edits while saving", () => {
  renderForm({ pending: true });

  expect(screen.getByRole("textbox")).toBeDisabled();
  expect(save()).toBeDisabled();
  expect(discard()).toBeDisabled();
});

test("shows the outcome", () => {
  renderForm({ saved: true, error: "Nope" });

  expect(screen.getByRole("status")).toHaveTextContent("Saved.");
  expect(screen.getByRole("alert")).toHaveTextContent("Nope");
});
