import { stubApi } from "../test-utils";
import { acceptInvite, getInvite, signUpWithInvite } from "./invites";

afterEach(() => vi.unstubAllGlobals());

const credentials = { email: "ana@example.com", password: "pw" };

test.each([
  ["getInvite", () => getInvite("t/1"), "GET", "/api/v1/invites/t%2F1"],
  [
    "signUpWithInvite",
    () => signUpWithInvite("t/1", { ...credentials, language: "en" }),
    "POST",
    "/api/v1/invites/t%2F1/signup",
  ],
  [
    "acceptInvite",
    () => acceptInvite("t/1"),
    "POST",
    "/api/v1/invites/t%2F1/accept",
  ],
])("%s calls its endpoint", async (_, call, method, url) => {
  const fetch = stubApi();

  await call();

  expect(fetch).toHaveBeenCalledWith(url, expect.objectContaining({ method }));
});

test("a network failure rejects", async () => {
  stubApi({ "/invites/t": ["offline"] });

  await expect(getInvite("t")).rejects.toThrow();
});
