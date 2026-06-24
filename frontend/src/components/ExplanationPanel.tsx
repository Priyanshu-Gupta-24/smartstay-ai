import { useState } from "react";
import type { ExplainPriceResponse } from "../types/pricing";
import { explainPrice } from "../api/client";

export default function ExplanationPanel({ predictionId }: { predictionId: string }) {
  const [explanation, setExplanation] = useState<ExplainPriceResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleExplain() {
    setLoading(true);
    setError(null);
    try {
      const res = await explainPrice(predictionId);
      setExplanation(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate explanation");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-surface border border-hairline rounded-lg p-6">
      <div className="flex items-center justify-between">
        <p className="text-[10px] tracking-[0.25em] text-text-faint font-mono uppercase">
          Why this rate
        </p>
        {!explanation && (
          <button
            onClick={handleExplain}
            disabled={loading}
            className="text-xs font-medium text-brass hover:text-brass-bright disabled:opacity-50"
          >
            {loading ? "Asking Gemini…" : "Explain →"}
          </button>
        )}
      </div>

      {error && <p className="text-negative text-xs font-mono mt-3">{error}</p>}

      {explanation && (
        <div className="mt-4 space-y-4">
          <p className="text-sm text-text-primary leading-relaxed">
            {explanation.summary}
          </p>

          <div>
            <p className="text-xs text-text-muted mb-2">Demand drivers</p>
            <ul className="space-y-1.5">
              {explanation.demand_drivers.map((driver, i) => (
                <li key={i} className="flex gap-2 text-sm text-text-primary">
                  <span className="text-brass">·</span>
                  {driver}
                </li>
              ))}
            </ul>
          </div>

          <div className="flex justify-between pt-3 border-t border-hairline text-sm">
            <span className="text-text-muted">Expected revenue impact</span>
            <span
              className={`tabular font-medium ${
                explanation.expected_revenue_impact_pct >= 0 ? "text-positive" : "text-negative"
              }`}
            >
              {explanation.expected_revenue_impact_pct >= 0 ? "+" : ""}
              {explanation.expected_revenue_impact_pct.toFixed(1)}%
            </span>
          </div>

          <div className="bg-ink border border-hairline rounded-md p-3">
            <p className="text-xs text-text-muted mb-1">Recommendation</p>
            <p className="text-sm text-text-primary">{explanation.recommendation}</p>
          </div>
        </div>
      )}
    </div>
  );
}
