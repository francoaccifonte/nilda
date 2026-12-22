import { TARTA } from "../test-utils";
import { readIngredients, rowOf } from "./ingredients";

test("a saved ingredient starts its row as entered", () => {
  expect(rowOf(0, TARTA.ingredients[0])).toEqual({
    key: 0,
    food: { id: 1, name: "Tomate" },
    amount: 2,
    unit: "portion:9",
  });
  expect(rowOf(1, TARTA.ingredients[1]).unit).toBe("kg");
});

test("reads each row's quantity in order", () => {
  const fields = new FormData();
  fields.append("amount", "2");
  fields.append("unit", "portion:9");
  fields.append("amount", "0.2");
  fields.append("unit", "kg");
  const rows = [
    { key: 3, food: { id: 1, name: "Tomate" } },
    { key: 5, food: { id: 3, name: "Arroz" } },
  ];

  expect(readIngredients(fields, rows)).toEqual([
    { food_id: 1, amount: 2, unit: "portion", portion_id: 9 },
    { food_id: 3, amount: 0.2, unit: "kg", portion_id: null },
  ]);
});
