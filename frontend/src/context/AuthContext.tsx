import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import type { Hotel } from "../types/auth";
import { clearToken, getCurrentHotel, getStoredToken, storeToken } from "../api/client";

interface AuthContextValue {
  hotel: Hotel | null;
  loading: boolean;
  setAuthenticated: (token: string, hotel: Hotel) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [hotel, setHotel] = useState<Hotel | null>(null);
  const [loading, setLoading] = useState(true);

  // On mount, if a token already exists (e.g. page refresh), validate it
  // against /auth/me rather than trusting it blindly — an expired token
  // should bounce back to the login screen, not render a broken dashboard.
  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      setLoading(false);
      return;
    }
    getCurrentHotel()
      .then(setHotel)
      .catch(() => clearToken())
      .finally(() => setLoading(false));
  }, []);

  function setAuthenticated(token: string, hotel: Hotel) {
    storeToken(token);
    setHotel(hotel);
  }

  function logout() {
    clearToken();
    setHotel(null);
  }

  return (
    <AuthContext.Provider value={{ hotel, loading, setAuthenticated, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
}
