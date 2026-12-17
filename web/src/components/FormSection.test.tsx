import { fireEvent, render, screen } from "@testing-library/react";

import FormSection from "./FormSection";

test("names its form and submits without leaving the page", () => {
  const onSubmit = vi.fn();
  render(
    <FormSection title="Household" onSubmit={onSubmit}>
      <button>Save</button>
    </FormSection>,
  );
  const form = screen.getByRole("form", { name: "Household" });

  const followed = fireEvent.submit(form);

  expect(onSubmit).toHaveBeenCalledTimes(1);
  expect(followed).toBe(false);
});
