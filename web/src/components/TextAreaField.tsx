import { useId, type TextareaHTMLAttributes } from "react";

type Props = TextareaHTMLAttributes<HTMLTextAreaElement> & { label: string };

export default function TextAreaField({ label, ...props }: Props) {
  const id = useId();

  return (
    <div className="mb-3 flex flex-col gap-1">
      <label
        htmlFor={id}
        className="text-xs font-semibold tracking-[0.12em] text-muted uppercase"
      >
        {label}
      </label>
      <textarea
        id={id}
        rows={6}
        className="min-h-11 border-b border-ink bg-transparent py-2"
        {...props}
      />
    </div>
  );
}
