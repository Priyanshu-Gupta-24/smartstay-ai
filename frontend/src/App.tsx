import { useState } from "react";
import Layout, { type Tab } from "./components/Layout";
import Dashboard from "./components/Dashboard";
import PricingForm from "./components/PricingForm";
import HistoryTable from "./components/HistoryTable";
import AuthScreen from "./components/AuthScreen";
import { useAuth } from "./context/AuthContext";

export default function App() {
  const [tab, setTab] = useState<Tab>("dashboard");
  const { hotel, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-ink flex items-center justify-center">
        <p className="text-text-muted text-sm font-mono">Loading…</p>
      </div>
    );
  }

  if (!hotel) {
    return <AuthScreen />;
  }

  return (
    <Layout active={tab} onChange={setTab}>
      {tab === "dashboard" && <Dashboard />}
      {tab === "pricing" && <PricingForm />}
      {tab === "history" && <HistoryTable />}
    </Layout>
  );
}
