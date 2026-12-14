import { stubApi } from "../test-utils";
import { csrf, logIn, logOut, me, signUp, updateMe } from "./auth";

afterEach(() => vi.unstubAllGlobals());

const credentials = { email: "ana@example.com", password: "pw" };

test.each([
  ["csrf", csrf, "GET", "/api/v1/auth/csrf"],
  ["me", me, "GET", "/api/v1/auth/me"],
  [
    "signUp",
    () => signUp({ ...credentials, household_name: "Casa", language: "en" }),
    "POST",
    "/api/v1/auth/signup",
  ],
  [
    "updateMe",
    () => updateMe({ language: "es-AR" }),
    "PATCH",
    "/api/v1/auth/me",
  ],
  ["logIn", () => logIn(credentials), "POST", "/api/v1/auth/login"],
  ["logOut", logOut, "POST", "/api/v1/auth/logout"],
])("%s calls its endpoint", async (_, call, method, url) => {
  const fetch = stubApi();

  await call();

  expect(fetch).toHaveBeenCalledWith(url, expect.objectContaining({ method }));
});
