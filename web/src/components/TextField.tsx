import { useId, type InputHTMLAttributes, type ReactNode } from "react";

type Props = InputHTMLAttributes<HTMLInputElement> & {
  label: string;
  /** Control shown beside the input. */
  action?: ReactNode;
};

export default function TextField({ label, action, ...props }: Props) {
  const id = useId();

  return (
    <div className="mb-3 flex flex-col gap-1">
      <label
        htmlFor={id}
        className="text-xs font-semibold tracking-[0.12em] text-muted uppercase"
      >
        {label}
      </label>
      <div className="flex gap-2">
        <input
          id={id}
          className="min-h-11 min-w-0 flex-1 border-b border-ink bg-transparent py-2 placeholder:font-serif placeholder:text-muted placeholder:italic"
          {...props}
        />
        {action}
      </div>
    </div>
  );
}
