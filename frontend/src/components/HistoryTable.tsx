import { useState } from "react";
import { useEffect } from "react";
import type { PredictionHistoryItem } from "../types/pricing";
import { getHistory, explainPrice } from "../api/client";

const PAGE_SIZE = 10;
const MONTH_ABBR = [
  "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
];

function formatINR(value: number): string {
  return value.toLocaleString("en-IN", { maximumFractionDigits: 0 });
}

export default function HistoryTable() {
  const [items, setItems] = useState<PredictionHistoryItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState<string | null>(null);
  const [explaining, setExplaining] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    getHistory(PAGE_SIZE, page * PAGE_SIZE)
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      })
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load history"))
      .finally(() => setLoading(false));
  }, [page]);

  async function handleExplain(item: PredictionHistoryItem) {
    // If already has explanation, just toggle expand
    if (item.ai_explanation) {
      setExpanded(expanded === item.id ? null : item.id);
      return;
    }
    // Otherwise call Gemini now and save it back into the row
    setExplaining(item.id);
    try {
      const res = await explainPrice(item.id);
      setItems((prev) =>
        prev.map((p) =>
          p.id === item.id
            ? {
                ...p,
                ai_explanation: res.summary,
                revenue_impact_pct: res.expected_revenue_impact_pct,
              }
            : p
        )
      );
      setExpanded(item.id);
    } catch {
      // silently fail — button will just be clickable again
    } finally {
      setExplaining(null);
    }
  }

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  return (
    <div>
      <header className="mb-8">
        <p className="text-[11px] tracking-[0.2em] text-brass font-mono uppercase">Ledger</p>
        <h2 className="text-2xl font-semibold tracking-tight mt-1">Quote history</h2>
      </header>

      {error && <p className="text-negative text-sm font-mono">{error}</p>}
      {loading && <p className="text-text-muted text-sm">Loading…</p>}

      {!loading && items.length === 0 && !error && (
        <div className="bg-surface border border-hairline rounded-lg p-10 text-center">
          <p className="text-text-muted text-sm">No quotes recorded yet.</p>
        </div>
      )}

      {items.length > 0 && (
        <div className="bg-surface border border-hairline rounded-lg overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-hairline text-left text-text-faint text-xs font-mono uppercase tracking-wider">
                <th className="px-5 py-3">Date</th>
                <th className="px-5 py-3">Month</th>
                <th className="px-5 py-3">Occ.</th>
                <th className="px-5 py-3">Nights</th>
                <th className="px-5 py-3">Guests</th>
                <th className="px-5 py-3">Base</th>
                <th className="px-5 py-3">Discount</th>
                <th className="px-5 py-3">Final price</th>
                <th className="px-5 py-3">Impact</th>
                <th className="px-5 py-3">Explanation</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => {
                const delta = ((item.predicted_price - item.base_price) / item.base_price) * 100;
                const isExpanded = expanded === item.id;
                const isExplaining = explaining === item.id;

                return (
                  <>
                    <tr
                      key={item.id}
                      className={`border-b border-hairline transition-colors ${
                        isExpanded ? "bg-surface-raised" : "hover:bg-surface-raised"
                      } ${isExpanded ? "" : "last:border-0"}`}
                    >
                      <td className="px-5 py-3 text-text-muted tabular text-xs whitespace-nowrap">
                        {new Date(item.created_at).toLocaleDateString("en-IN")}
                      </td>
                      <td className="px-5 py-3">{MONTH_ABBR[item.month]}</td>
                      <td className="px-5 py-3 tabular">{Math.round(item.occupancy_rate * 100)}%</td>
                      <td className="px-5 py-3 tabular">{item.duration_of_stay}</td>
                      <td className="px-5 py-3 tabular">{item.num_guests}</td>
                      <td className="px-5 py-3 tabular text-text-muted whitespace-nowrap">
                        ₹{formatINR(item.base_price)}
                      </td>
                      <td className="px-5 py-3 tabular text-text-muted">
                        {item.discount_pct > 0 ? `${item.discount_pct}%` : "—"}
                      </td>
                      <td className="px-5 py-3 tabular font-medium whitespace-nowrap">
                        ₹{formatINR(item.final_price)}{" "}
                        <span className={delta >= 0 ? "text-positive" : "text-negative"}>
                          ({delta >= 0 ? "+" : ""}
                          {delta.toFixed(0)}%)
                        </span>
                      </td>
                      <td className="px-5 py-3 tabular text-xs whitespace-nowrap">
                        {item.revenue_impact_pct != null ? (
                          <span
                            className={
                              item.revenue_impact_pct >= 0 ? "text-positive" : "text-negative"
                            }
                          >
                            {item.revenue_impact_pct >= 0 ? "+" : ""}
                            {item.revenue_impact_pct.toFixed(1)}%
                          </span>
                        ) : (
                          <span className="text-text-faint">—</span>
                        )}
                      </td>
                      <td className="px-5 py-3">
                        <button
                          onClick={() => handleExplain(item)}
                          disabled={isExplaining}
                          className="text-xs text-brass hover:text-brass-bright disabled:opacity-40 whitespace-nowrap"
                        >
                          {isExplaining
                            ? "Asking…"
                            : item.ai_explanation
                            ? isExpanded
                              ? "Hide ↑"
                              : "Show ↓"
                            : "Explain →"}
                        </button>
                      </td>
                    </tr>

                    {isExpanded && item.ai_explanation && (
                      <tr key={`${item.id}-exp`} className="border-b border-hairline last:border-0 bg-ink">
                        <td colSpan={10} className="px-5 py-4">
                          <div className="grid grid-cols-[1fr_auto] gap-6 items-start">
                            <div>
                              <p className="text-[10px] tracking-[0.2em] text-text-faint font-mono uppercase mb-2">
                                AI Explanation
                              </p>
                              <p className="text-sm text-text-primary leading-relaxed">
                                {item.ai_explanation}
                              </p>
                            </div>
                            {item.revenue_impact_pct != null && (
                              <div className="text-right shrink-0">
                                <p className="text-[10px] tracking-[0.2em] text-text-faint font-mono uppercase mb-1">
                                  Revenue impact
                                </p>
                                <p
                                  className={`tabular text-xl font-semibold ${
                                    item.revenue_impact_pct >= 0
                                      ? "text-positive"
                                      : "text-negative"
                                  }`}
                                >
                                  {item.revenue_impact_pct >= 0 ? "+" : ""}
                                  {item.revenue_impact_pct.toFixed(1)}%
                                </p>
                              </div>
                            )}
                          </div>
                        </td>
                      </tr>
                    )}
                  </>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {totalPages > 1 && (
        <div className="flex items-center justify-between mt-4 text-sm">
          <button
            disabled={page === 0}
            onClick={() => setPage((p) => p - 1)}
            className="text-text-muted hover:text-text-primary disabled:opacity-30"
          >
            ← Newer
          </button>
          <span className="text-xs font-mono text-text-faint">
            Page {page + 1} of {totalPages}
          </span>
          <button
            disabled={page >= totalPages - 1}
            onClick={() => setPage((p) => p + 1)}
            className="text-text-muted hover:text-text-primary disabled:opacity-30"
          >
            Older →
          </button>
        </div>
      )}
    </div>
  );
}