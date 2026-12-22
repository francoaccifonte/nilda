import { useEffect, useId, useState, type KeyboardEvent } from "react";
import { useTranslation } from "react-i18next";

import { searchFoods, type FoodSummary } from "../api/foods";
import { searchRecipes, type RecipeSummary } from "../api/recipes";

export const DEBOUNCE_MS = 250;
export const MIN_QUERY = 2;

/** A food, or a recipe when `recipe` is set. */
export type Picked = FoodSummary & { recipe?: boolean };

type Props = {
  label: string;
  /** The food picked at first; its name fills the input. */
  value?: Picked | null;
  /** Called with the picked food, or null once the text changes again. */
  onChange: (food: Picked | null) => void;
  /** Also lists the household's recipes, first. */
  withRecipes?: boolean;
  /** Ends the list with "New home-made recipe", which calls this. */
  onNewRecipe?: () => void;
};

const found = <T,>({ status, data }: { status: number; data: unknown }) =>
  status === 200 ? (data as T[]) : [];

/** A text input that searches foods as you type and lists them to pick one. */
export default function FoodCombobox({
  label,
  value = null,
  onChange,
  withRecipes = false,
  onNewRecipe,
}: Props) {
  const { t } = useTranslation();
  const id = useId();
  const listId = `${id}-list`;
  const [query, setQuery] = useState(value?.name ?? "");
  // Searching starts on typing and stops once a food is picked.
  const [typing, setTyping] = useState(false);
  const [options, setOptions] = useState<Picked[]>([]);
  // A search answered: the new recipe option shows even without results.
  const [searched, setSearched] = useState(false);
  const [active, setActive] = useState(-1);

  useEffect(() => {
    const q = query.trim();
    if (!typing || q.length < MIN_QUERY) return;
    let current = true;
    const show = (picks: Picked[]) => {
      if (!current) return;
      setOptions(picks);
      setSearched(true);
      setActive(-1);
    };
    const timer = setTimeout(() => {
      const recipes = withRecipes
        ? searchRecipes(q).then((reply) =>
            found<RecipeSummary>(reply).map(({ id, name }) => ({
              id,
              name,
              recipe: true,
            })),
          )
        : Promise.resolve([]);
      Promise.all([recipes, searchFoods(q).then(found<FoodSummary>)])
        .then((lists) => show(lists.flat()))
        .catch(() => show([]));
    }, DEBOUNCE_MS);
    return () => {
      current = false;
      clearTimeout(timer);
    };
  }, [query, typing, withRecipes]);

  function type(text: string) {
    setQuery(text);
    setTyping(true);
    if (text.trim().length < MIN_QUERY) close();
    onChange(null);
  }

  function close() {
    setOptions([]);
    setSearched(false);
  }

  function pick(food: Picked) {
    setQuery(food.name);
    setTyping(false);
    close();
    onChange(food);
  }

  function newRecipe() {
    close();
    onNewRecipe?.();
  }

  const withNew = onNewRecipe !== undefined && searched;
  const count = options.length + (withNew ? 1 : 0);

  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (!count) return;
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const step = event.key === "ArrowDown" ? 1 : -1;
      setActive((active + step + count) % count);
    } else if (event.key === "Enter" && active >= 0) {
      event.preventDefault();
      if (active < options.length) pick(options[active]);
      else newRecipe();
    } else if (event.key === "Escape") {
      close();
    }
  }

  const open = count > 0;
  const option = (index: number) =>
    `cursor-pointer px-3 py-1 break-words ${index === active ? "bg-brand-50" : ""}`;

  return (
    <div className="relative mb-3 flex min-w-0 flex-col gap-1">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        role="combobox"
        autoComplete="off"
        aria-autocomplete="list"
        aria-expanded={open}
        aria-controls={listId}
        aria-activedescendant={active >= 0 ? `${listId}-${active}` : undefined}
        className="min-w-0 rounded border border-gray-300 px-3 py-1"
        value={query}
        onChange={(event) => type(event.target.value)}
        onKeyDown={onKeyDown}
        onBlur={close}
      />
      {open && (
        <ul
          id={listId}
          role="listbox"
          aria-label={label}
          className="absolute top-full z-10 max-h-60 w-full overflow-auto rounded border border-gray-300 bg-white shadow"
        >
          {options.map((food, index) => (
            <li
              key={`${food.recipe ? "recipe" : "food"}-${food.id}`}
              id={`${listId}-${index}`}
              role="option"
              aria-selected={index === active}
              className={option(index)}
              // Keeps the focus in the input, so blurring doesn't close the list first.
              onMouseDown={(event) => event.preventDefault()}
              onClick={() => pick(food)}
            >
              {food.name}
              {food.recipe && (
                <span className="ml-2 text-sm text-gray-700">
                  {t("log.recipe")}
                </span>
              )}
            </li>
          ))}
          {withNew && (
            <li
              id={`${listId}-${options.length}`}
              role="option"
              aria-selected={active === options.length}
              className={`${option(options.length)} font-semibold text-brand-700`}
              onMouseDown={(event) => event.preventDefault()}
              onClick={newRecipe}
            >
              {t("log.newRecipe")}
            </li>
          )}
        </ul>
      )}
    </div>
  );
}
