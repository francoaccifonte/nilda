import { fireEvent, screen } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, type Reply } from "../test-utils";
import LogoutButton from "./LogoutButton";

afterEach(() => vi.unstubAllGlobals());

function logOutWith(replies: Reply[]) {
  const fetch = stubApi({ "/auth/logout": replies });
  const { setMe } = renderWithAuth(<LogoutButton />, { me: ME });
  fireEvent.click(screen.getByRole("button", { name: "Log out" }));
  return { fetch, setMe };
}

const urls = (fetch: ReturnType<typeof stubApi>) =>
  fetch.mock.calls.map(([url]) => url);

test.each([204, 401])(
  "a %i ends the session and opens the login page",
  async (status) => {
    const { setMe } = logOutWith([[status]]);

    expect(await screen.findByText("at /accounts/login/")).toBeInTheDocument();
    expect(setMe).toHaveBeenCalledWith(null);
  },
);

test("a 403 fetches a new CSRF token and retries", async () => {
  const { fetch } = logOutWith([[403], [204]]);

  expect(await screen.findByText("at /accounts/login/")).toBeInTheDocument();
  expect(urls(fetch)).toEqual([
    "/api/v1/auth/logout",
    "/api/v1/auth/csrf",
    "/api/v1/auth/logout",
  ]);
});

test.each<[string, Reply, string]>([
  [
    "a repeated 403",
    [403, { detail: "CSRF check Failed" }],
    "CSRF check Failed",
  ],
  ["a 500", [500], "Something went wrong. Try again."],
  ["a network failure", "offline", "Something went wrong. Try again."],
])("%s shows an error and keeps the session", async (_, reply, message) => {
  const { setMe } = logOutWith([reply]);

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(setMe).not.toHaveBeenCalled();
});
