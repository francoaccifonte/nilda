import { errorDetail, GENERIC_ERROR } from "./errors";

test("returns the API's detail", () => {
  expect(errorDetail({ detail: "Nope" })).toBe("Nope");
});

test.each([null, {}, { detail: [1] }])("falls back for %j", (data) => {
  expect(errorDetail(data)).toBe(GENERIC_ERROR);
});
