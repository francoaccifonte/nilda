import type { ReactNode } from "react";

export default function Card({
  title,
  children,
}: {
  title?: string;
  children: ReactNode;
}) {
  return (
    <section className="rounded-lg bg-white p-6 shadow">
      {title && (
        <h1 className="mb-4 text-xl font-bold text-brand-700">{title}</h1>
      )}
      {children}
    </section>
  );
}
