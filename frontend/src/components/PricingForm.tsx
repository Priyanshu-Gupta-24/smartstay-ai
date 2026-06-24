import { useState } from "react";
import type { PredictPriceRequest, PredictPriceResponse } from "../types/pricing";
import { predictPrice } from "../api/client";
import ExplanationPanel from "./ExplanationPanel";

const MONTHS = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

const DEFAULT_FORM: PredictPriceRequest = {
  occupancy_rate: 0.7,
  month: 12,
  is_weekend: false,
  is_holiday: false,
  local_event_score: 2,
  competitor_price: 4500,
  base_price: 4000,
  duration_of_stay: 2,
  num_guests: 2,
  discount_pct: 0,
};

function formatINR(value: number): string {
  return value.toLocaleString("en-IN", { maximumFractionDigits: 0 });
}

export default function PricingForm() {
  const [form, setForm] = useState<PredictPriceRequest>(DEFAULT_FORM);
  const [result, setResult] = useState<PredictPriceResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function update<K extends keyof PredictPriceRequest>(key: K, value: PredictPriceRequest[K]) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await predictPrice(form);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to get a price recommendation");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <header className="mb-8">
        <p className="text-[11px] tracking-[0.2em] text-brass font-mono uppercase">
          New Quote
        </p>
        <h2 className="text-2xl font-semibold tracking-tight mt-1">
          Generate a price recommendation
        </h2>
        <p className="text-text-muted text-sm mt-2 max-w-lg">
          Enter the stay details — occupancy, month, length of stay, guests,
          and what the competition is charging. The model returns a
          recommended rate in ₹; Gemini explains why.
        </p>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-[1fr_320px] gap-8">
        <form onSubmit={handleSubmit} className="space-y-5">
          <FieldRow label="Occupancy rate" hint={`${Math.round(form.occupancy_rate * 100)}%`}>
            <input
              type="range"
              min={0}
              max={1}
              step={0.01}
              value={form.occupancy_rate}
              onChange={(e) => update("occupancy_rate", Number(e.target.value))}
              className="w-full accent-[#c99348]"
            />
          </FieldRow>

          <FieldRow label="Month">
            <select
              value={form.month}
              onChange={(e) => update("month", Number(e.target.value))}
              className="w-full bg-surface border border-hairline rounded-md px-3 py-2 text-sm focus:border-brass outline-none"
            >
              {MONTHS.map((m, i) => (
                <option key={m} value={i + 1}>
                  {m}
                </option>
              ))}
            </select>
          </FieldRow>

          <div className="flex gap-6">
            <Toggle
              label="Weekend"
              checked={form.is_weekend}
              onChange={(v) => update("is_weekend", v)}
            />
            <Toggle
              label="Holiday"
              checked={form.is_holiday}
              onChange={(v) => update("is_holiday", v)}
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <NumberField
              label="Length of stay (nights)"
              value={form.duration_of_stay}
              min={1}
              max={30}
              onChange={(v) => update("duration_of_stay", v)}
            />
            <NumberField
              label="Number of guests"
              value={form.num_guests}
              min={1}
              max={20}
              onChange={(v) => update("num_guests", v)}
            />
          </div>

          <FieldRow label="Local event score" hint={`${form.local_event_score.toFixed(1)} / 10`}>
            <input
              type="range"
              min={0}
              max={10}
              step={0.1}
              value={form.local_event_score}
              onChange={(e) => update("local_event_score", Number(e.target.value))}
              className="w-full accent-[#c99348]"
            />
          </FieldRow>

          <div className="grid grid-cols-2 gap-4">
            <NumberField
              label="Base price (₹/night)"
              value={form.base_price}
              min={1}
              onChange={(v) => update("base_price", v)}
            />
            <NumberField
              label="Competitor price (₹/night)"
              value={form.competitor_price}
              min={1}
              onChange={(v) => update("competitor_price", v)}
            />
          </div>

          <FieldRow label="Promo discount" hint={`${form.discount_pct}%`}>
            <input
              type="range"
              min={0}
              max={75}
              step={1}
              value={form.discount_pct}
              onChange={(e) => update("discount_pct", Number(e.target.value))}
              className="w-full accent-[#c99348]"
            />
          </FieldRow>

          <button
            type="submit"
            disabled={loading}
            className="w-full mt-2 bg-brass hover:bg-brass-bright disabled:opacity-50 text-ink font-semibold py-3 rounded-md transition-colors text-sm"
          >
            {loading ? "Pricing…" : "Get recommended price"}
          </button>

          {error && <p className="text-negative text-sm font-mono">{error}</p>}
        </form>

        <div className="space-y-6">
          <TariffCard result={result} loading={loading} />
          {result && <ExplanationPanel predictionId={result.prediction_id} />}
        </div>
      </div>
    </div>
  );
}

function FieldRow({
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
      <div className="flex items-baseline justify-between mb-2">
        <label className="text-sm text-text-muted">{label}</label>
        {hint && <span className="text-xs font-mono text-brass tabular">{hint}</span>}
      </div>
      {children}
    </div>
  );
}

function NumberField({
  label,
  value,
  min,
  max,
  onChange,
}: {
  label: string;
  value: number;
  min?: number;
  max?: number;
  onChange: (v: number) => void;
}) {
  return (
    <div>
      <label className="text-sm text-text-muted block mb-2">{label}</label>
      <input
        type="number"
        value={value}
        min={min}
        max={max}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full bg-surface border border-hairline rounded-md px-3 py-2 text-sm font-mono tabular focus:border-brass outline-none"
      />
    </div>
  );
}

function Toggle({
  label,
  checked,
  onChange,
}: {
  label: string;
  checked: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <button type="button" onClick={() => onChange(!checked)} className="flex items-center gap-2">
      <span
        className={`w-9 h-5 rounded-full relative transition-colors ${
          checked ? "bg-brass" : "bg-hairline"
        }`}
      >
        <span
          className={`absolute top-0.5 left-0.5 w-4 h-4 rounded-full bg-ink transition-transform ${
            checked ? "translate-x-4" : ""
          }`}
        />
      </span>
      <span className="text-sm text-text-muted">{label}</span>
    </button>
  );
}

function TariffCard({
  result,
  loading,
}: {
  result: PredictPriceResponse | null;
  loading: boolean;
}) {
  const delta = result?.price_delta_pct ?? 0;
  const isUp = delta > 0;
  const hasDiscount = (result?.discount_pct ?? 0) > 0;

  return (
    <div className="relative bg-surface border border-hairline rounded-lg p-6 overflow-hidden">
      <div className="absolute -top-3 -right-3 w-10 h-10 bg-ink rotate-45 border-b border-l border-hairline" />

      <p className="text-[10px] tracking-[0.25em] text-text-faint font-mono uppercase">
        Rate Recommendation
      </p>

      {loading && <p className="text-text-muted text-sm mt-4">Calculating…</p>}

      {!loading && !result && (
        <p className="text-text-faint text-sm mt-4">
          Submit the form to generate tonight's rate.
        </p>
      )}

      {result && (
        <>
          {hasDiscount ? (
            <>
              <p className="tabular text-lg text-text-faint line-through mt-3">
                ₹{formatINR(result.predicted_price)}
              </p>
              <p className="tabular text-4xl font-semibold text-text-primary">
                ₹{formatINR(result.final_price)}
              </p>
              <p className="text-xs text-brass mt-1">{result.discount_pct}% promo applied</p>
            </>
          ) : (
            <p className="tabular text-4xl font-semibold mt-3 text-text-primary">
              ₹{formatINR(result.final_price)}
            </p>
          )}

          <p
            className={`tabular text-sm mt-1 font-medium ${
              isUp ? "text-positive" : delta < 0 ? "text-negative" : "text-text-muted"
            }`}
          >
            {isUp ? "▲" : delta < 0 ? "▼" : "—"} {Math.abs(delta).toFixed(1)}% vs base
          </p>

          <div className="mt-5 pt-4 border-t border-hairline space-y-2 text-xs font-mono text-text-muted">
            <Row label="Base price" value={`₹${formatINR(result.base_price)}`} />
            <Row label="Competitor" value={`₹${formatINR(result.competitor_price)}`} />
            <Row label="Model" value={result.model_used.replace("_", " ")} />
          </div>
        </>
      )}
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between">
      <span>{label}</span>
      <span className="text-text-primary tabular">{value}</span>
    </div>
  );
}
