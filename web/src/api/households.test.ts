import { stubApi } from "../test-utils";
import {
  createInvite,
  getHousehold,
  getTimeZones,
  selectHousehold,
  updateHousehold,
} from "./households";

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

test.each([
  ["getHousehold", () => getHousehold(7), "/api/v1/households/7"],
  ["getTimeZones", () => getTimeZones(), "/api/v1/time-zones"],
])("%s reads its endpoint", async (_, call, url) => {
  const fetch = stubApi();

  await call();

  expect(fetch).toHaveBeenCalledWith(
    url,
    expect.objectContaining({ method: "GET" }),
  );
});

test("updateHousehold patches the household", async () => {
  const fetch = stubApi();

  await updateHousehold(7, { name: "Cabin", time_zone: "UTC" });

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/households/7",
    expect.objectContaining({
      method: "PATCH",
      body: JSON.stringify({ name: "Cabin", time_zone: "UTC" }),
    }),
  );
});

test("a network failure reaches the caller", async () => {
  stubApi({ "/households/7": ["offline"] });

  await expect(getHousehold(7)).rejects.toThrow("Failed to fetch");
});
