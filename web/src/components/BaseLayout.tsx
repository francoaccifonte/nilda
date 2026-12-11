import type { ReactNode } from "react";

export default function BaseLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-brand-50 font-sans text-gray-900">
      <header className="bg-brand-600 px-6 py-4 text-xl font-semibold text-white">
        Nilda
      </header>
      <main className="mx-auto max-w-3xl p-6">{children}</main>
    </div>
  );
}
