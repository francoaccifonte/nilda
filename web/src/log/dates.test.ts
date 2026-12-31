import { addDays, datesBetween, todayIn } from "./dates";

// 02:30 UTC on 2026-12-22: still the 21st in Buenos Aires (UTC-3).
const NOW = new Date("2026-12-22T02:30:00Z");

test.each([
  ["America/Argentina/Buenos_Aires", "2026-12-21"],
  ["UTC", "2026-12-22"],
  ["Asia/Tokyo", "2026-12-22"],
])("today in %s is %s", (timeZone, expected) => {
  expect(todayIn(timeZone, NOW)).toBe(expected);
});

test("an unknown time zone throws", () => {
  expect(() => todayIn("Mars/Olympus", NOW)).toThrow(RangeError);
});

test.each([
  ["2026-12-21", 1, "2026-12-22"],
  ["2026-12-31", 1, "2027-01-01"],
  ["2027-03-01", -1, "2027-02-28"],
  ["2028-03-01", -1, "2028-02-29"],
])("%s plus %i days is %s", (date, days, expected) => {
  expect(addDays(date, days)).toBe(expected);
});

test("lists the dates of a range, both ends included", () => {
  expect(datesBetween("2026-12-30", "2027-01-02")).toEqual([
    "2026-12-30",
    "2026-12-31",
    "2027-01-01",
    "2027-01-02",
  ]);
  expect(datesBetween("2027-01-02", "2027-01-02")).toEqual(["2027-01-02"]);
});

test("a range ending before it starts has no dates", () => {
  expect(datesBetween("2027-01-02", "2027-01-01")).toEqual([]);
});
