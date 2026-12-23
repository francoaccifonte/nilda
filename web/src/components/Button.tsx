import type { ButtonHTMLAttributes } from "react";

const VARIANTS = {
  primary: "bg-ink px-4 text-paper",
  secondary: "text-ink hover:underline",
  add: "font-semibold text-accent hover:underline",
} as const;

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: keyof typeof VARIANTS;
};

export default function Button({
  variant = "primary",
  type = "button",
  className = "",
  children,
  ...props
}: Props) {
  return (
    <button
      type={type}
      className={`min-h-11 disabled:opacity-50 ${VARIANTS[variant]} ${className}`}
      {...props}
    >
      {variant === "add" && <span aria-hidden="true">+ </span>}
      {children}
    </button>
  );
}
