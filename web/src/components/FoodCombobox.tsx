import { useEffect, useId, useState, type KeyboardEvent } from "react";

import { searchFoods, type FoodSummary } from "../api/foods";

export const DEBOUNCE_MS = 250;
export const MIN_QUERY = 2;

type Props = {
  label: string;
  /** The food picked at first; its name fills the input. */
  value?: FoodSummary | null;
  /** Called with the picked food, or null once the text changes again. */
  onChange: (food: FoodSummary | null) => void;
};

/** A text input that searches foods as you type and lists them to pick one. */
export default function FoodCombobox({ label, value = null, onChange }: Props) {
  const id = useId();
  const listId = `${id}-list`;
  const [query, setQuery] = useState(value?.name ?? "");
  // Searching starts on typing and stops once a food is picked.
  const [typing, setTyping] = useState(false);
  const [options, setOptions] = useState<FoodSummary[]>([]);
  const [active, setActive] = useState(-1);

  useEffect(() => {
    const q = query.trim();
    if (!typing || q.length < MIN_QUERY) return;
    let current = true;
    const show = (found: FoodSummary[]) => {
      if (!current) return;
      setOptions(found);
      setActive(-1);
    };
    const timer = setTimeout(() => {
      searchFoods(q)
        .then(({ status, data }) =>
          show(status === 200 ? (data as FoodSummary[]) : []),
        )
        .catch(() => show([]));
    }, DEBOUNCE_MS);
    return () => {
      current = false;
      clearTimeout(timer);
    };
  }, [query, typing]);

  function type(text: string) {
    setQuery(text);
    setTyping(true);
    if (text.trim().length < MIN_QUERY) setOptions([]);
    onChange(null);
  }

  function pick(food: FoodSummary) {
    setQuery(food.name);
    setTyping(false);
    setOptions([]);
    onChange(food);
  }

  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (!options.length) return;
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const step = event.key === "ArrowDown" ? 1 : -1;
      setActive((active + step + options.length) % options.length);
    } else if (event.key === "Enter" && active >= 0) {
      event.preventDefault();
      pick(options[active]);
    } else if (event.key === "Escape") {
      setOptions([]);
    }
  }

  const open = options.length > 0;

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
        onBlur={() => setOptions([])}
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
              key={food.id}
              id={`${listId}-${index}`}
              role="option"
              aria-selected={index === active}
              className={`cursor-pointer px-3 py-1 break-words ${index === active ? "bg-brand-50" : ""}`}
              // Keeps the focus in the input, so blurring doesn't close the list first.
              onMouseDown={(event) => event.preventDefault()}
              onClick={() => pick(food)}
            >
              {food.name}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
