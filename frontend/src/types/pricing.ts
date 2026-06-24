// Mirrors backend/app/schemas/pricing.py and auth.py — keep these in sync manually.

export type ModelChoice = "random_forest" | "xgboost";

export interface PredictPriceRequest {
  occupancy_rate: number;
  month: number; // 1-12
  is_weekend: boolean;
  is_holiday: boolean;
  local_event_score: number;
  competitor_price: number; // INR
  base_price: number; // INR
  duration_of_stay: number; // nights
  num_guests: number;
  discount_pct: number;
  model?: ModelChoice;
}

export interface PredictPriceResponse {
  prediction_id: string;
  predicted_price: number;
  final_price: number;
  model_used: string;
  base_price: number;
  competitor_price: number;
  price_delta_pct: number;
  discount_pct: number;
}

export interface ExplainPriceResponse {
  prediction_id: string;
  direction: "increase" | "decrease" | "no_change";
  summary: string;
  demand_drivers: string[];
  expected_revenue_impact_pct: number;
  recommendation: string;
}

export interface PredictionHistoryItem {
  id: string;
  occupancy_rate: number;
  month: number;
  is_weekend: boolean;
  is_holiday: boolean;
  local_event_score: number;
  competitor_price: number;
  base_price: number;
  duration_of_stay: number;
  num_guests: number;
  discount_pct: number;
  predicted_price: number;
  final_price: number;
  model_used: string;
  ai_explanation: string | null;
  revenue_impact_pct: number | null;
  created_at: string;
}

export interface PredictionHistoryResponse {
  total: number;
  items: PredictionHistoryItem[];
}

export interface DashboardResponse {
  total_predictions: number;
  average_predicted_price: number;
  average_price_delta_pct: number;
  model_usage_split: Record<string, number>;
  price_trend: { date: string; avg_price: number }[];
}
