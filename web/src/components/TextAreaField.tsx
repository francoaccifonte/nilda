import { useId, type TextareaHTMLAttributes } from "react";

type Props = TextareaHTMLAttributes<HTMLTextAreaElement> & { label: string };

export default function TextAreaField({ label, ...props }: Props) {
  const id = useId();

  return (
    <div className="mb-3 flex flex-col gap-1">
      <label htmlFor={id}>{label}</label>
      <textarea
        id={id}
        rows={6}
        className="rounded border border-gray-300 px-3 py-1"
        {...props}
      />
    </div>
  );
}
