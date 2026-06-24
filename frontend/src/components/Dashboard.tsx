import { useEffect, useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { DashboardResponse } from "../types/pricing";
import { getDashboard } from "../api/client";

export default function Dashboard() {
  const [data, setData] = useState<DashboardResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getDashboard()
      .then(setData)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load dashboard"));
  }, []);

  return (
    <div>
      <header className="mb-8">
        <p className="text-[11px] tracking-[0.2em] text-brass font-mono uppercase">
          Overview
        </p>
        <h2 className="text-2xl font-semibold tracking-tight mt-1">Revenue analytics</h2>
      </header>

      {error && <p className="text-negative text-sm font-mono">{error}</p>}

      {!data && !error && (
        <p className="text-text-muted text-sm">Loading…</p>
      )}

      {data && data.total_predictions === 0 && (
        <EmptyState />
      )}

      {data && data.total_predictions > 0 && (
        <>
          <div className="grid grid-cols-3 gap-4 mb-8">
            <Kpi label="Total quotes" value={String(data.total_predictions)} />
            <Kpi
              label="Avg. recommended price"
              value={`₹${data.average_predicted_price.toLocaleString("en-IN", { maximumFractionDigits: 0 })}`}
            />
            <Kpi
              label="Avg. delta vs base"
              value={`${data.average_price_delta_pct >= 0 ? "+" : ""}${data.average_price_delta_pct.toFixed(1)}%`}
              tone={data.average_price_delta_pct >= 0 ? "positive" : "negative"}
            />
          </div>

          <div className="bg-surface border border-hairline rounded-lg p-6 mb-8">
            <p className="text-[10px] tracking-[0.25em] text-text-faint font-mono uppercase mb-4">
              Price trend
            </p>
            {data.price_trend.length >= 1 ? (
              <ResponsiveContainer width="100%" height={240}>
                <AreaChart data={data.price_trend}>
                  <defs>
                    <linearGradient id="brassFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#c99348" stopOpacity={0.35} />
                      <stop offset="100%" stopColor="#c99348" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="#2A3548" vertical={false} />
                  <XAxis
                    dataKey="date"
                    stroke="#5e6678"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                  />
                  <YAxis
                    stroke="#5e6678"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                    width={50}
                  />
                  <Tooltip
                    contentStyle={{
                      background: "#1f2a3d",
                      border: "1px solid #2A3548",
                      borderRadius: 6,
                      fontSize: 12,
                    }}
                    formatter={(value) => [`₹${(value??0).toLocaleString("en-IN")}`, "Recommended price"]}
                    labelFormatter={(label, payload) => {
                    if (payload && payload[0]) {
                      const d = payload[0].payload;
                      const months = ["","Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
                      return `${label} · ${months[d.month]} · ${d.occupancy}% occ`;
                    }
                    return label;
                  }}
                  />
                  <Area
                    type="monotone"
                    dataKey="avg_price"
                    stroke="#c99348"
                    fill="url(#brassFill)"
                    strokeWidth={2}
                    dot={{ fill: "#c99348", r: 3 }}
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-text-faint text-sm">
                Generate a few more quotes to see a trend.
              </p>
            )}
          </div>

          <div className="bg-surface border border-hairline rounded-lg p-6">
            <p className="text-[10px] tracking-[0.25em] text-text-faint font-mono uppercase mb-4">
              Model usage
            </p>
            <div className="flex gap-6">
              {Object.entries(data.model_usage_split).map(([model, count]) => (
                <div key={model}>
                  <p className="tabular text-2xl font-semibold">{count}</p>
                  <p className="text-xs text-text-muted capitalize">
                    {model.replace("_", " ")}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}

function Kpi({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone?: "positive" | "negative";
}) {
  const color =
    tone === "positive" ? "text-positive" : tone === "negative" ? "text-negative" : "text-text-primary";
  return (
    <div className="bg-surface border border-hairline rounded-lg p-5">
      <p className="text-xs text-text-muted mb-2">{label}</p>
      <p className={`tabular text-2xl font-semibold ${color}`}>{value}</p>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="bg-surface border border-hairline rounded-lg p-10 text-center">
      <p className="text-text-muted text-sm">
        No quotes yet. Head to{" "}
        <span className="text-brass font-medium">New Quote</span> to generate your
        first price recommendation.
      </p>
    </div>
  );
}
