import { useId, type SelectHTMLAttributes } from "react";

type Props = SelectHTMLAttributes<HTMLSelectElement> & {
  label: string;
  options: { value: string; label: string }[];
};

export default function SelectField({ label, options, ...props }: Props) {
  const id = useId();

  return (
    <div className="mb-3 flex flex-col gap-1">
      <label
        htmlFor={id}
        className="text-xs font-semibold tracking-[0.12em] text-muted uppercase"
      >
        {label}
      </label>
      <select
        id={id}
        className="min-h-11 border-b border-ink bg-transparent py-2"
        {...props}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </div>
  );
}
