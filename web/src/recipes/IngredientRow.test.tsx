import { fireEvent, screen } from "@testing-library/react";

import { stubApi, TOMATE, renderWithAuth } from "../test-utils";
import IngredientRow from "./IngredientRow";

afterEach(() => vi.unstubAllGlobals());

function open(food: { id: number; name: string } | null = null) {
  stubApi({
    "/foods?q=tomate": [[200, [{ id: 1, name: "Tomate" }]]],
    "/foods/1": [[200, TOMATE]],
  });
  const props = { onFood: vi.fn(), onLoading: vi.fn(), onRemove: vi.fn() };
  renderWithAuth(
    <IngredientRow
      number={2}
      food={food}
      amount={2}
      unit="portion:9"
      {...props}
    />,
  );
  return props;
}

test("starts from its food, amount and portion once the portions load", async () => {
  const { onLoading } = open({ id: 1, name: "Tomate" });

  expect(
    screen.getByRole("group", { name: "Ingredient 2" }),
  ).toBeInTheDocument();
  expect(onLoading).toHaveBeenLastCalledWith(true);
  expect(
    await screen.findByRole("option", { name: "1 cherry" }),
  ).toBeInTheDocument();
  expect(onLoading).toHaveBeenLastCalledWith(false);
  expect(screen.getByLabelText("Amount")).toHaveValue(2);
  expect(screen.getByLabelText("Unit")).toHaveValue("portion:9");
});

test("reports the food picked", async () => {
  const { onFood } = open();

  fireEvent.change(screen.getByRole("combobox", { name: "Food" }), {
    target: { value: "tomate" },
  });
  fireEvent.click(await screen.findByRole("option", { name: "Tomate" }));

  expect(onFood).toHaveBeenLastCalledWith({ id: 1, name: "Tomate" });
});

test("removes itself", () => {
  const { onRemove } = open();

  fireEvent.click(screen.getByRole("button", { name: "Remove ingredient 2" }));

  expect(onRemove).toHaveBeenCalled();
});
