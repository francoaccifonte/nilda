import { useEffect, useId, useRef, type ReactNode } from "react";
import { createPortal } from "react-dom";

/**
 * A modal dialog, shown while it's rendered. It sits at the end of the page, so
 * a form in it isn't nested in the form that opened it; Escape closes it.
 */
export default function Dialog({
  title,
  onClose,
  children,
}: {
  title: string;
  onClose: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  const heading = useId();

  useEffect(() => {
    const dialog = ref.current!;
    // Some browsers, and jsdom, can't show it as a modal.
    if (dialog.showModal) dialog.showModal();
    else dialog.setAttribute("open", "");
    const close = () => onClose();
    dialog.addEventListener("close", close);
    return () => {
      dialog.removeEventListener("close", close);
      dialog.close?.();
    };
  }, [onClose]);

  return createPortal(
    <dialog
      ref={ref}
      aria-labelledby={heading}
      className="m-auto w-full max-w-2xl border border-ink bg-paper p-6 font-sans text-ink backdrop:bg-ink/40"
    >
      <h1 id={heading} className="mb-4 font-serif text-[30px] leading-tight">
        {title}
      </h1>
      {children}
    </dialog>,
    document.body,
  );
}
