import { ARROZ_LINE } from "../test-utils";
import i18n from "../i18n";
import { choiceOf, enteredLabel, readQuantity } from "./quantity";

function form(amount: string, unit: string) {
  const fields = new FormData();
  fields.set("amount", amount);
  fields.set("unit", unit);
  return fields;
}

test.each([
  [{ unit: "g" as const, portion: null }, "g"],
  [{ unit: "kg" as const, portion: null }, "kg"],
  [
    { unit: "portion" as const, portion: { id: 9, description: "1 large" } },
    "portion:9",
  ],
])("the picker value of %j is %s", (line, choice) => {
  expect(choiceOf({ ...ARROZ_LINE, ...line })).toBe(choice);
});

test.each([
  ["g", { amount: 150, unit: "g", portion_id: null }],
  ["kg", { amount: 150, unit: "kg", portion_id: null }],
  ["portion:9", { amount: 150, unit: "portion", portion_id: 9 }],
])("reads %s as a quantity", (unit, quantity) => {
  expect(readQuantity(form("150", unit))).toEqual(quantity);
});

test.each([
  ["g", null, null],
  ["kg", null, "0.5 kg"],
  ["portion", { description: "1 large" }, "0.5 × 1 large"],
])("what was entered in %s reads %j", (unit, portion, label) => {
  expect(enteredLabel(i18n.t, "0.5", unit, portion)).toBe(label);
});
