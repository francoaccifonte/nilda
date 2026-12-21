import { fireEvent, screen, waitFor } from "@testing-library/react";

import { ME, renderWithAuth, TOMATE } from "../test-utils";
import FoodForm from "./FoodForm";

const ALFAJOR = { ...TOMATE, id: 9, name: "Alfajor", source: "custom" };

function open(
  reply: { status: number; data: unknown } | Error,
  food?: typeof ALFAJOR,
) {
  const save = vi.fn(async () => {
    if (reply instanceof Error) throw reply;
    return reply;
  });
  const { setMe } = renderWithAuth(
    <FoodForm title="New food" food={food} save={save} />,
    { me: ME, route: "/start" },
  );
  return { save, setMe };
}

const field = (label: string) => screen.getByLabelText(label);
const type = (label: string, value: string) =>
  fireEvent.change(field(label), { target: { value } });
const submit = () =>
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

test("sends the label, with empty values as unknown", async () => {
  const { save } = open({ status: 201, data: ALFAJOR });

  type("Name", "Alfajor");
  type("Values are per (g)", "30");
  type("Energy (kcal)", "120");
  submit();

  await waitFor(() =>
    expect(save).toHaveBeenCalledWith({
      name: "Alfajor",
      grams: 30,
      kcal: 120,
      protein_g: null,
      carbs_g: null,
      fat_g: null,
      fiber_g: null,
      sugar_g: null,
      sat_fat_g: null,
      sodium_mg: null,
    }),
  );
});

test("opens the saved food", async () => {
  open({ status: 201, data: ALFAJOR });

  type("Name", "Alfajor");
  submit();

  expect(await screen.findByText("at /foods/9/")).toBeInTheDocument();
});

test("values default to per 100 g", () => {
  open({ status: 201, data: ALFAJOR });

  expect(field("Values are per (g)")).toHaveValue(100);
});

test("an edited food starts from its values per 100 g", () => {
  open({ status: 200, data: ALFAJOR }, ALFAJOR);

  expect(field("Name")).toHaveValue("Alfajor");
  expect(field("Energy (kcal)")).toHaveValue(18);
  expect(field("Sugars (g)")).toHaveValue(null);
  expect(screen.getByRole("link", { name: "Cancel" })).toHaveAttribute(
    "href",
    "/foods/9/",
  );
});

test.each<[string, { status: number; data: unknown } | Error, string]>([
  [
    "a 422",
    { status: 422, data: { detail: "Grams must be more than 0" } },
    "Grams must be more than 0",
  ],
  ["a 500", { status: 500, data: null }, "Something went wrong. Try again."],
  ["a network failure", new TypeError(), "Something went wrong. Try again."],
])("shows an error when saving gets %s", async (_, reply, message) => {
  open(reply);

  type("Name", "Alfajor");
  submit();

  expect(await screen.findByRole("alert")).toHaveTextContent(message);
  expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
});

test("ends the session when saving finds it expired", async () => {
  const { setMe } = open({ status: 401, data: null });

  type("Name", "Alfajor");
  submit();

  await waitFor(() => expect(setMe).toHaveBeenCalledWith(null));
});
