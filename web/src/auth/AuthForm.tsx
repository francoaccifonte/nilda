import { useState, type FormEvent, type ReactNode } from "react";
import { useTranslation } from "react-i18next";

import Button from "../components/Button";
import Card from "../components/Card";

export default function AuthForm({
  title,
  submitLabel,
  onSubmit,
  children,
  footer,
}: {
  title: string;
  submitLabel: string;
  /** Resolves to the error message to show, or null on success. */
  onSubmit: (values: Record<string, string>) => Promise<string | null>;
  children: ReactNode;
  footer: ReactNode;
}) {
  const { t } = useTranslation();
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
      setError(t("auth.errors.generic"));
    } finally {
      setPending(false);
    }
  }

  return (
    <Card title={title}>
      <form onSubmit={(event) => void submit(event)}>
        {children}
        {error && (
          <p role="alert" className="mb-3 text-red-700">
            {error}
          </p>
        )}
        <Button type="submit" disabled={pending}>
          {submitLabel}
        </Button>
      </form>
      <p className="mt-4">{footer}</p>
    </Card>
  );
}
