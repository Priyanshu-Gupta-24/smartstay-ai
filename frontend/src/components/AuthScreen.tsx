import { useState } from "react";
import { login, signup } from "../api/client";
import { useAuth } from "../context/AuthContext";

type Mode = "login" | "signup";

export default function AuthScreen() {
  const [mode, setMode] = useState<Mode>("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [city, setCity] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { setAuthenticated } = useAuth();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res =
        mode === "login"
          ? await login({ email, password })
          : await signup({ name, email, password, city });
      setAuthenticated(res.access_token, res.hotel);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-ink flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-2 mb-2">
            <span className="w-2 h-2 rounded-full bg-brass-bright shadow-[0_0_8px_var(--color-brass-bright)]" />
            <span className="text-[11px] tracking-[0.2em] text-text-muted font-mono uppercase">
              SmartStay AI
            </span>
          </div>
          <h1 className="text-2xl font-semibold tracking-tight">Pricing Desk</h1>
          <p className="text-text-muted text-sm mt-1">
            {mode === "login" ? "Sign in to your property" : "Register your property"}
          </p>
        </div>

        <div className="bg-surface border border-hairline rounded-lg p-6">
          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === "signup" && (
              <Field label="Hotel / property name">
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full bg-ink border border-hairline rounded-md px-3 py-2 text-sm focus:border-brass outline-none"
                  placeholder="Hotel Taj Heritage"
                />
              </Field>
            )}

            <Field label="Email">
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full bg-ink border border-hairline rounded-md px-3 py-2 text-sm focus:border-brass outline-none"
                placeholder="owner@yourhotel.in"
              />
            </Field>

            {mode === "signup" && (
              <Field label="City">
                <input
                  type="text"
                  required
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  className="w-full bg-ink border border-hairline rounded-md px-3 py-2 text-sm focus:border-brass outline-none"
                  placeholder="Jaipur"
                />
              </Field>
            )}

            <Field label="Password" hint={mode === "signup" ? "min. 8 characters" : undefined}>
              <input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-ink border border-hairline rounded-md px-3 py-2 text-sm font-mono focus:border-brass outline-none"
                placeholder="••••••••"
              />
            </Field>

            {error && <p className="text-negative text-sm font-mono">{error}</p>}

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-brass hover:bg-brass-bright disabled:opacity-50 text-ink font-semibold py-2.5 rounded-md transition-colors text-sm"
            >
              {loading ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}
            </button>
          </form>
        </div>

        <p className="text-center text-sm text-text-muted mt-5">
          {mode === "login" ? "New property?" : "Already registered?"}{" "}
          <button
            onClick={() => {
              setMode(mode === "login" ? "signup" : "login");
              setError(null);
            }}
            className="text-brass hover:text-brass-bright font-medium"
          >
            {mode === "login" ? "Register here" : "Sign in instead"}
          </button>
        </p>
      </div>
    </div>
  );
}

function Field({
  label,
  hint,
  children,
}: {
  label: string;
  hint?: string;
  children: React.ReactNode;
}) {
  return (
    <div>
      <div className="flex items-baseline justify-between mb-1.5">
        <label className="text-xs text-text-muted">{label}</label>
        {hint && <span className="text-[10px] text-text-faint font-mono">{hint}</span>}
      </div>
      {children}
    </div>
  );
}
