import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import SignUpPage from "./SignUpPage";

afterEach(() => vi.unstubAllGlobals());

function signUpWith(reply: Reply) {
  const fetch = stubApi({ "/auth/signup": [reply] });
  const { setMe } = renderWithAuth(<SignUpPage />);
  for (const [label, value] of [
    ["Email", "ana@example.com"],
    ["Password", "correct-horse"],
    ["Household name", "Casa"],
  ]) {
    fireEvent.change(screen.getByLabelText(label), { target: { value } });
  }
  fireEvent.click(screen.getByRole("button", { name: "Sign up" }));
  return { fetch, setMe };
}

test("sends the form and starts the session", async () => {
  const { fetch, setMe } = signUpWith([201, ME]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(ME));
  expect(JSON.parse(fetch.mock.calls[0][1]!.body as string)).toEqual({
    email: "ana@example.com",
    password: "correct-horse",
    household_name: "Casa",
  });
});

test.each<[string, Reply, string]>([
  ["409", [409, { detail: "Email already registered" }], "already registered"],
  ["422", [422, { detail: "This password is too short." }], "too short"],
  ["403", [403, { detail: "boom" }], "Something went wrong. Try again."],
  ["500", [500], "Something went wrong. Try again."],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows the error for a %s", async (_, reply, message) => {
  const { setMe } = signUpWith(reply);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(setMe).not.toHaveBeenCalled();
});

test("links to the login page", () => {
  renderWithAuth(<SignUpPage />);

  fireEvent.click(screen.getByRole("link", { name: "Log in" }));

  expect(screen.getByText("at /accounts/login/")).toBeInTheDocument();
});
