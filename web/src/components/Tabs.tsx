import { useId, type ReactNode } from "react";

type Props<Id extends string> = {
  tabs: { id: Id; label: string }[];
  active: Id;
  onSelect: (id: Id) => void;
  /** Why the other tabs can't be opened; they can when there is none. */
  lockedReason?: string;
  children: ReactNode;
};

/** A row of tabs and the panel of the active one. */
export default function Tabs<Id extends string>({
  tabs,
  active,
  onSelect,
  lockedReason,
  children,
}: Props<Id>) {
  const id = useId();

  return (
    <>
      <div role="tablist" className="flex gap-1 border-b border-gray-300">
        {tabs.map((tab) => {
          const locked = lockedReason !== undefined && tab.id !== active;
          return (
            <span key={tab.id} className="group relative">
              <button
                type="button"
                role="tab"
                id={`${id}-${tab.id}`}
                aria-selected={tab.id === active}
                // Not `disabled`, so the reason can still be focused and read.
                aria-disabled={locked}
                aria-describedby={locked ? `${id}-reason` : undefined}
                onClick={() => !locked && onSelect(tab.id)}
                className="border-b-2 border-transparent px-3 py-2 text-brand-700 aria-disabled:cursor-not-allowed aria-disabled:opacity-50 aria-selected:border-brand-600 aria-selected:font-bold"
              >
                {tab.label}
              </button>
              {locked && (
                <span
                  aria-hidden="true"
                  className="pointer-events-none invisible absolute top-full left-1/2 z-10 mt-1 w-48 -translate-x-1/2 rounded bg-gray-900 px-2 py-1 text-sm text-white group-focus-within:visible group-hover:visible"
                >
                  {lockedReason}
                </span>
              )}
            </span>
          );
        })}
      </div>
      {lockedReason !== undefined && (
        <span id={`${id}-reason`} role="tooltip" className="sr-only">
          {lockedReason}
        </span>
      )}
      <div role="tabpanel" aria-labelledby={`${id}-${active}`} className="pt-4">
        {children}
      </div>
    </>
  );
}
