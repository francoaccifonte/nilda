import { stubApi } from "../test-utils";
import { addLine, deleteLine, getDay, updateLine } from "./log";

afterEach(() => vi.unstubAllGlobals());

const LINE = {
  meal_type: "lunch" as const,
  food_id: 3,
  amount: 2,
  unit: "portion" as const,
  portion_id: 9,
};

test.each([
  ["getDay", () => getDay("2026-12-21"), "GET", "/api/v1/log/2026-12-21"],
  [
    "addLine",
    () => addLine("2026-12-21", LINE),
    "POST",
    "/api/v1/log/2026-12-21/items",
  ],
  [
    "updateLine",
    () => updateLine(7, { ate_at: null }),
    "PATCH",
    "/api/v1/log/items/7",
  ],
  ["deleteLine", () => deleteLine(7), "DELETE", "/api/v1/log/items/7"],
])("%s calls its endpoint", async (_, call, method, url) => {
  const fetch = stubApi();

  await call();

  expect(fetch).toHaveBeenCalledWith(url, expect.objectContaining({ method }));
});

test("sends the line in the body", async () => {
  const fetch = stubApi();

  await addLine("2026-12-21", LINE);

  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/log/2026-12-21/items",
    expect.objectContaining({ body: JSON.stringify(LINE) }),
  );
});

test("a failure status is returned to the caller", async () => {
  stubApi({ "/log/items/7": [[404, { detail: "Not Found" }]] });

  expect(await deleteLine(7)).toEqual({
    status: 404,
    data: { detail: "Not Found" },
  });
});
