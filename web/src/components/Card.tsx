import type { ReactNode } from "react";

export default function Card({
  title,
  children,
}: {
  title?: string;
  children: ReactNode;
}) {
  return (
    <section className="border-b border-rule py-6">
      {title && (
        <h1 className="mb-4 font-serif text-[30px] leading-tight">{title}</h1>
      )}
      {children}
    </section>
  );
}
