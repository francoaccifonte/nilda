import { stubApi } from "../test-utils";
import { createInvite, selectHousehold } from "./households";

afterEach(() => vi.unstubAllGlobals());

test.each([
  ["selectHousehold", selectHousehold, "/api/v1/households/7/select"],
  ["createInvite", createInvite, "/api/v1/households/7/invites"],
])("%s posts to its endpoint", async (_, call, url) => {
  const fetch = stubApi();

  await call(7);

  expect(fetch).toHaveBeenCalledWith(
    url,
    expect.objectContaining({ method: "POST" }),
  );
});

test("a failure status is returned to the caller", async () => {
  stubApi({ "/households/7/invites": [[403, { detail: "no" }]] });

  expect(await createInvite(7)).toEqual({
    status: 403,
    data: { detail: "no" },
  });
});
