import type { ReactNode } from "react";

/** A page's eyebrow and serif title, its actions on the right, over an ink rule. */
export default function PageHeader({
  eyebrow,
  title,
  actions,
}: {
  eyebrow?: string;
  title: string;
  actions?: ReactNode;
}) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-4 border-b border-ink pb-4">
      <div>
        {eyebrow && (
          <p className="text-xs font-semibold tracking-[0.12em] text-accent uppercase">
            {eyebrow}
          </p>
        )}
        <h1 className="mt-1.5 font-serif text-[56px] leading-none tracking-[-0.03em]">
          {title}
        </h1>
      </div>
      {actions && <div className="flex flex-wrap gap-5">{actions}</div>}
    </header>
  );
}
