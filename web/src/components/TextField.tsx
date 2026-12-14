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
      <label htmlFor={id}>{label}</label>
      <div className="flex gap-2">
        <input
          id={id}
          className="min-w-0 flex-1 rounded border border-gray-300 px-3 py-1"
          {...props}
        />
        {action}
      </div>
    </div>
  );
}
