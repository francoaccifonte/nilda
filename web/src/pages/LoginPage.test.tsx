import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import LoginPage from "./LoginPage";

afterEach(() => vi.unstubAllGlobals());

function logInWith(reply: Reply) {
  const fetch = stubApi({ "/auth/login": [reply] });
  const { setMe } = renderWithAuth(<LoginPage />);
  for (const [label, value] of [
    ["Email", "ana@example.com"],
    ["Password", "correct-horse"],
  ]) {
    fireEvent.change(screen.getByLabelText(label), { target: { value } });
  }
  fireEvent.click(screen.getByRole("button", { name: "Log in" }));
  return { fetch, setMe };
}

test("sends the credentials and starts the session", async () => {
  const { fetch, setMe } = logInWith([200, ME]);

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(ME));
  expect(JSON.parse(fetch.mock.calls[0][1]!.body as string)).toEqual({
    email: "ana@example.com",
    password: "correct-horse",
  });
});

test.each<[string, Reply, string]>([
  ["401", [401, { detail: "Invalid email or password" }], "Invalid email"],
  ["422", [422, { detail: "email: too long" }], "email: too long"],
  ["500", [500], "Something went wrong. Try again."],
  ["network failure", "offline", "Something went wrong. Try again."],
])("shows the error for a %s", async (_, reply, message) => {
  const { setMe } = logInWith(reply);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(setMe).not.toHaveBeenCalled();
});

test("links to the sign-up page", () => {
  renderWithAuth(<LoginPage />);

  expect(screen.getByRole("link", { name: "Sign up" })).toHaveAttribute(
    "href",
    "/accounts/signup/",
  );
});
