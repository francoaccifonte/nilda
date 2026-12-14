import { useId, type InputHTMLAttributes } from "react";

type Props = InputHTMLAttributes<HTMLInputElement> & { label: string };

export default function TextField({ label, ...props }: Props) {
  const id = useId();

  return (
    <div className="mb-3 flex flex-col gap-1">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        className="rounded border border-gray-300 px-3 py-1"
        {...props}
      />
    </div>
  );
}
