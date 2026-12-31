import { useState, type FormEvent, type ReactNode } from "react";

import { GENERIC_ERROR } from "../api/errors";
import Button from "../components/Button";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";

export default function AuthForm({
  title,
  submitLabel,
  disabled = false,
  onSubmit,
  children,
  footer,
}: {
  title: string;
  submitLabel: string;
  disabled?: boolean;
  /** Resolves to the error message to show, or null on success. */
  onSubmit: (values: Record<string, string>) => Promise<string | null>;
  children: ReactNode;
  footer: ReactNode;
}) {
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    setPending(true);
    setError(null);
    try {
      setError(await onSubmit(values as Record<string, string>));
    } catch {
      setError(GENERIC_ERROR);
    } finally {
      setPending(false);
    }
  }

  return (
    <>
      <PageHeader title={title} />
      <Card>
        <form onSubmit={(event) => void submit(event)}>
          {children}
          {error && (
            <p role="alert" className="mb-3 text-accent">
              {error}
            </p>
          )}
          <Button type="submit" disabled={pending || disabled}>
            {submitLabel}
          </Button>
        </form>
        <p className="mt-4">{footer}</p>
      </Card>
    </>
  );
}
