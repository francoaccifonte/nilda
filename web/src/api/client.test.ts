import { apiFetch } from "./client";

afterEach(() => vi.unstubAllGlobals());

test("sends the CSRF token from the cookie on unsafe requests", async () => {
  const fetch = vi.fn(async () => new Response(null, { status: 204 }));
  vi.stubGlobal("fetch", fetch);
  document.cookie = "csrftoken=abc";

  await apiFetch("/auth/logout", { method: "POST" });

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/auth/logout",
    expect.objectContaining({ headers: { "X-CSRFToken": "abc" } }),
  );
});

test("accepts an empty 204 that claims to be JSON", async () => {
  const headers = { "Content-Type": "application/json" };
  vi.stubGlobal(
    "fetch",
    async () => new Response(null, { status: 204, headers }),
  );

  expect(await apiFetch("/auth/csrf")).toEqual({ status: 204, data: null });
});
