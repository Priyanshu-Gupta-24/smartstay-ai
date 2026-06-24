import type { ReactNode } from "react";
import { useAuth } from "../context/AuthContext";

export type Tab = "dashboard" | "pricing" | "history";

interface LayoutProps {
  active: Tab;
  onChange: (tab: Tab) => void;
  children: ReactNode;
}

const NAV_ITEMS: { id: Tab; label: string }[] = [
  { id: "dashboard", label: "Dashboard" },
  { id: "pricing", label: "New Quote" },
  { id: "history", label: "Ledger" },
];

export default function Layout({ active, onChange, children }: LayoutProps) {
  const { hotel, logout } = useAuth();

  return (
    <div className="min-h-screen flex bg-ink">
      <aside className="w-60 shrink-0 border-r border-hairline flex flex-col">
        <div className="px-6 py-7 border-b border-hairline">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-brass-bright shadow-[0_0_8px_var(--color-brass-bright)]" />
            <span className="text-[11px] tracking-[0.2em] text-text-muted font-mono uppercase">
              SmartStay AI
            </span>
          </div>
          <h1 className="mt-2 text-lg font-semibold tracking-tight">
            Pricing Desk
          </h1>
        </div>

        <nav className="flex-1 py-4">
          {NAV_ITEMS.map((item) => {
            const isActive = active === item.id;
            return (
              <button
                key={item.id}
                onClick={() => onChange(item.id)}
                className={`group w-full flex items-center gap-3 px-6 py-3 text-left transition-colors ${
                  isActive ? "text-text-primary" : "text-text-muted hover:text-text-primary"
                }`}
              >
                <span
                  className={`block w-[3px] h-5 rounded-full transition-colors ${
                    isActive ? "bg-brass-bright" : "bg-hairline group-hover:bg-hairline-bright"
                  }`}
                />
                <span className="text-sm font-medium">{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="px-6 py-5 border-t border-hairline">
          {hotel && (
            <div className="mb-3">
              <p className="text-sm font-medium text-text-primary truncate">{hotel.name}</p>
              <p className="text-xs text-text-muted">{hotel.city}</p>
            </div>
          )}
          <button
            onClick={logout}
            className="text-xs text-text-faint hover:text-negative transition-colors"
          >
            Sign out
          </button>
        </div>
      </aside>

      <main className="flex-1 min-w-0">
        <div className="max-w-5xl mx-auto px-8 py-10">{children}</div>
      </main>
    </div>
  );
}
