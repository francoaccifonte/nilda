import { useId, type FormEvent, type ReactNode } from "react";

/** A titled form inside a card, separated from what is above it. */
export default function FormSection({
  title,
  onSubmit,
  children,
}: {
  title: string;
  onSubmit: () => void;
  children: ReactNode;
}) {
  const id = useId();

  function submit(event: FormEvent) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <form
      aria-labelledby={id}
      onSubmit={submit}
      className="mt-6 border-t border-gray-300 pt-4"
    >
      <h2 id={id} className="mb-3 text-lg font-bold text-brand-700">
        {title}
      </h2>
      {children}
    </form>
  );
}
