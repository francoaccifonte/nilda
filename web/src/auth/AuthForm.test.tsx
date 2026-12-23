import { fireEvent, render, screen, waitFor } from "@testing-library/react";

import AuthForm from "./AuthForm";

function renderForm(onSubmit: () => Promise<string | null>) {
  const submit = vi.fn(onSubmit);
  render(
    <AuthForm title="Title" submitLabel="Send" onSubmit={submit} footer="foot">
      <input name="email" defaultValue="ana@example.com" />
    </AuthForm>,
  );
  const button = screen.getByRole("button", { name: "Send" });
  return { submit, button };
}

test("passes the field values to onSubmit", async () => {
  const { submit, button } = renderForm(async () => null);

  fireEvent.click(button);

  expect(
    screen.getByRole("heading", { level: 1, name: "Title" }),
  ).toBeInTheDocument();
  expect(submit).toHaveBeenCalledWith({ email: "ana@example.com" });
  await waitFor(() => expect(button).toBeEnabled());
  expect(screen.queryByRole("alert")).toBeNull();
});

test("disables the button while submitting", async () => {
  let finish: (error: null) => void = () => {};
  const { button } = renderForm(
    () => new Promise((resolve) => (finish = resolve)),
  );

  fireEvent.click(button);
  expect(button).toBeDisabled();

  finish(null);
  await waitFor(() => expect(button).toBeEnabled());
});

test.each<[string, () => Promise<string | null>, string]>([
  ["returned", async () => "Nope", "Nope"],
  [
    "thrown",
    async () => {
      throw new TypeError("Failed to fetch");
    },
    "Something went wrong. Try again.",
  ],
])("shows a %s error", async (_, onSubmit, message) => {
  const { button } = renderForm(onSubmit);

  fireEvent.click(button);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
});
