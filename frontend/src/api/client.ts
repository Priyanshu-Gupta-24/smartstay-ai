import axios from "axios";
import type {
  DashboardResponse,
  ExplainPriceResponse,
  PredictPriceRequest,
  PredictPriceResponse,
  PredictionHistoryResponse,
} from "../types/pricing";
import type { Hotel, HotelLoginRequest, HotelSignupRequest, TokenResponse } from "../types/auth";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";
const TOKEN_STORAGE_KEY = "smartstay_token";

const client = axios.create({ baseURL: API_BASE_URL, timeout: 30000 });

// Attach the bearer token to every outgoing request if we have one.
// Reading from localStorage per-request (rather than caching it once at
// module load) means a fresh login in the same tab is picked up
// immediately without needing to recreate the axios instance.
client.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// On a 401, the token is dead (expired/invalid) — clear it so the app's
// auth guard redirects to login instead of silently retrying forever.
client.interceptors.response.use(
  (res) => res,
  (error) => {
    if (axios.isAxiosError(error) && error.response?.status === 401) {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
    return Promise.reject(error);
  }
);

function normalizeError(error: unknown): string {
  if (axios.isAxiosError(error)) {
    return error.response?.data?.detail ?? error.message ?? "Unexpected network error";
  }
  return "Unexpected error";
}

// ---------- auth ----------

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function storeToken(token: string) {
  localStorage.setItem(TOKEN_STORAGE_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_STORAGE_KEY);
}

export async function signup(payload: HotelSignupRequest): Promise<TokenResponse> {
  try {
    const { data } = await client.post<TokenResponse>("/auth/signup", payload);
    return data;
  } catch (e) {
    throw new Error(normalizeError(e));
  }
}

export async function login(payload: HotelLoginRequest): Promise<TokenResponse> {
  try {
    const { data } = await client.post<TokenResponse>("/auth/login", payload);
    return data;
  } catch (e) {
    throw new Error(normalizeError(e));
  }
}

export async function getCurrentHotel(): Promise<Hotel> {
  try {
    const { data } = await client.get<Hotel>("/auth/me");
    return data;
  } catch (e) {
    throw new Error(normalizeError(e));
  }
}

// ---------- pricing ----------

export async function predictPrice(
  payload: PredictPriceRequest
): Promise<PredictPriceResponse> {
  try {
    const { data } = await client.post<PredictPriceResponse>("/predict-price", payload);
    return data;
  } catch (e) {
    throw new Error(normalizeError(e));
  }
}

export async function explainPrice(predictionId: string): Promise<ExplainPriceResponse> {
  try {
    const { data } = await client.post<ExplainPriceResponse>("/explain-price", {
      prediction_id: predictionId,
    });
    return data;
  } catch (e) {
    throw new Error(normalizeError(e));
  }
}

export async function getHistory(
  limit = 10,
  offset = 0
): Promise<PredictionHistoryResponse> {
  try {
    const { data } = await client.get<PredictionHistoryResponse>("/history", {
      params: { limit, offset },
    });
    return data;
  } catch (e) {
    throw new Error(normalizeError(e));
  }
}

export async function getDashboard(): Promise<DashboardResponse> {
  try {
    const { data } = await client.get<DashboardResponse>("/dashboard");
    return data;
  } catch (e) {
    throw new Error(normalizeError(e));
  }
}
