import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, stubApi, TARTA, TOMATE } from "../test-utils";
import RecipeForm from "./RecipeForm";

afterEach(() => vi.unstubAllGlobals());

const ARROZ = { ...TOMATE, id: 3, name: "Arroz blanco, cocido", portions: [] };

function open(
  reply: { status: number; data: unknown } | Error,
  recipe?: typeof TARTA,
) {
  stubApi({
    "/foods/1": [[200, TOMATE]],
    "/foods/3": [[200, ARROZ]],
  });
  const save = vi.fn(async () => {
    if (reply instanceof Error) throw reply;
    return reply;
  });
  const onSaved = vi.fn();
  const { setMe } = renderWithAuth(
    <RecipeForm
      title="New recipe"
      recipe={recipe}
      save={save}
      onSaved={onSaved}
      cancel={<a href="/recipes/">Cancel</a>}
    />,
    { me: ME },
  );
  return { save, onSaved, setMe };
}

const type = (label: string, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
const saveButton = () => screen.getByRole("button", { name: "Save" });

test("sends the name, servings, notes and each ingredient", async () => {
  const tomate = { ...TARTA, ingredients: [TARTA.ingredients[0]] };
  const { save, onSaved } = open({ status: 200, data: TARTA }, tomate);
  // Saving waits for the ingredient's portions.
  await waitFor(() => expect(saveButton()).toBeEnabled());

  type("Name", "Tarta de tomate");
  type("Servings", "1.5");
  type("Notes", "Al horno");
  type("Amount", "3");
  fireEvent.click(saveButton());

  await waitFor(() => expect(onSaved).toHaveBeenCalledWith(TARTA));
  expect(save).toHaveBeenCalledWith({
    name: "Tarta de tomate",
    servings: 1.5,
    notes: "Al horno",
    ingredients: [{ food_id: 1, amount: 3, unit: "portion", portion_id: 9 }],
  });
});

test("a new ingredient row starts empty", () => {
  open({ status: 201, data: TARTA });

  fireEvent.click(screen.getByRole("button", { name: "Add ingredient" }));

  expect(screen.getByRole("combobox", { name: "Food" })).toHaveValue("");
  expect(screen.getByLabelText("Unit")).toHaveValue("g");
});

test("a recipe can be saved without ingredients, yielding 1 serving", async () => {
  const { save } = open({ status: 201, data: TARTA });

  type("Name", "Guiso");
  fireEvent.click(saveButton());

  await waitFor(() =>
    expect(save).toHaveBeenCalledWith({
      name: "Guiso",
      servings: 1,
      notes: "",
      ingredients: [],
    }),
  );
});

test("an edited recipe starts from its values and ingredients", async () => {
  open({ status: 200, data: TARTA }, TARTA);

  expect(screen.getByLabelText("Name")).toHaveValue("Tarta de papa");
  expect(screen.getByLabelText("Servings")).toHaveValue(2);
  expect(screen.getByLabelText("Notes")).toHaveValue(TARTA.notes);
  expect(
    await screen.findByRole("option", { name: "1 cherry" }),
  ).toBeInTheDocument();
  await waitFor(() => expect(saveButton()).toBeEnabled());
  const [tomate, arroz] = screen.getAllByLabelText("Unit");
  expect(tomate).toHaveValue("portion:9");
  expect(arroz).toHaveValue("kg");
});

test("removing an ingredient leaves it out", async () => {
  const { save } = open({ status: 200, data: TARTA }, TARTA);
  await waitFor(() => expect(saveButton()).toBeEnabled());

  fireEvent.click(screen.getByRole("button", { name: "Remove ingredient 1" }));
  fireEvent.click(saveButton());

  await waitFor(() =>
    expect(save).toHaveBeenCalledWith(
      expect.objectContaining({
        ingredients: [
          { food_id: 3, amount: 0.2, unit: "kg", portion_id: null },
        ],
      }),
    ),
  );
});

test("can't save while an ingredient has no food", () => {
  open({ status: 201, data: TARTA });

  fireEvent.click(screen.getByRole("button", { name: "Add ingredient" }));

  expect(saveButton()).toBeDisabled();
});

test("shows the API's error", async () => {
  const { onSaved } = open({
    status: 422,
    data: { detail: "Servings must be more than 0" },
  });

  type("Name", "Tarta");
  fireEvent.click(saveButton());

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Servings must be more than 0",
  );
  expect(onSaved).not.toHaveBeenCalled();
});

test("a network failure shows the generic error", async () => {
  open(new TypeError("Failed to fetch"));

  type("Name", "Tarta");
  fireEvent.click(saveButton());

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Something went wrong. Try again.",
  );
});

test("a lost session logs out", async () => {
  const { setMe } = open({ status: 401, data: { detail: "Unauthorized" } });

  type("Name", "Tarta");
  fireEvent.click(saveButton());

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
