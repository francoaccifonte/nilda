type Props<T extends string> = {
  legend: string;
  options: { value: T; label: string }[];
  selected: T[];
  onChange: (selected: T[]) => void;
};

export default function CheckboxGroup<T extends string>({
  legend,
  options,
  selected,
  onChange,
}: Props<T>) {
  return (
    <fieldset className="mb-3">
      <legend className="mb-1 text-xs font-semibold tracking-[0.12em] text-muted uppercase">
        {legend}
      </legend>
      <div className="flex flex-wrap gap-4">
        {options.map(({ value, label }) => (
          <label key={value} className="flex min-h-11 items-center gap-1">
            <input
              type="checkbox"
              className="accent-accent"
              checked={selected.includes(value)}
              onChange={(event) =>
                onChange(
                  event.target.checked
                    ? [...selected, value]
                    : selected.filter((other) => other !== value),
                )
              }
            />
            {label}
          </label>
        ))}
      </div>
    </fieldset>
  );
}
