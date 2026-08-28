import React, { useState } from "react";
import { api } from "../../services/api";
import { DecisionResponse } from "../../types";
import { Sparkles, ShieldCheck, ShoppingCart, AlertTriangle, ArrowRight, RefreshCw } from "lucide-react";

export const BuyerView: React.FC = () => {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [decision, setDecision] = useState<DecisionResponse | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [driftSimulated, setDriftSimulated] = useState(false);
  const [checkoutSuccess, setCheckoutSuccess] = useState(false);

  const handleStartMission = async (customQuery?: string) => {
    const q = customQuery || query;
    if (!q) return;
    setLoading(true);
    setCheckoutSuccess(false);
    try {
      let currentSessionId = sessionId;
      if (!currentSessionId) {
        const sess = await api.createSession("m_urban_stride_01", "AI Buyer (Hackathon Demo)");
        currentSessionId = sess.id;
        setSessionId(currentSessionId);
      }
      const dec = await api.submitIntent(currentSessionId, q);
      setDecision(dec);
    } catch (e) {
      console.error("Failed to process intent", e);
    } finally {
      setLoading(false);
    }
  };

  const handleCheckout = async () => {
    if (!decision || !sessionId) return;
    setLoading(true);
    try {
      const order = await api.createRazorpayOrder(sessionId, decision.id);
      setCheckoutSuccess(true);
    } catch (e) {
      console.error("Checkout failed", e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto p-6 space-y-8">
      {/* Header */}
      <div className="flex justify-between items-center border-b border-slate-800 pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
            <Sparkles className="w-6 h-6 text-sky-400" />
            AI Buyer Commerce Experience
          </h1>
          <p className="text-sm text-slate-400">
            Express complex shopping intent. SELLABLE adapts commercial proposals under strict merchant guardrails.
          </p>
        </div>
        <div className="text-xs px-3 py-1 bg-emerald-950 text-emerald-300 border border-emerald-800 rounded-full font-mono">
          Razorpay Test Mode Active
        </div>
      </div>

      {/* Preset Missions */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Quick Hackathon Scenarios</label>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => {
              setQuery("I need lightweight trail running shoes size 10 under Rs 4500 with moisture-wicking socks");
              handleStartMission("I need lightweight trail running shoes size 10 under Rs 4500 with moisture-wicking socks");
            }}
            className="px-3 py-1.5 bg-slate-900 hover:bg-slate-800 border border-slate-700 rounded-lg text-xs text-slate-200 transition"
          >
            🏃 Multi-Item Intent (AOV Bundle)
          </button>
          <button
            onClick={() => {
              setQuery("Need competitive road running shoes max budget Rs 4000");
              handleStartMission("Need competitive road running shoes max budget Rs 4000");
            }}
            className="px-3 py-1.5 bg-slate-900 hover:bg-slate-800 border border-slate-700 rounded-lg text-xs text-slate-200 transition"
          >
            💰 Budget Constrained (Concession)
          </button>
          <button
            onClick={() => {
              setQuery("Looking for Apex Carbon Trail size 10");
              handleStartMission("Looking for Apex Carbon Trail size 10");
            }}
            className="px-3 py-1.5 bg-slate-900 hover:bg-slate-800 border border-slate-700 rounded-lg text-xs text-slate-200 transition"
          >
            🛡️ Protected Flagship (0% Discount Gate)
          </button>
        </div>
      </div>

      {/* Intent Input */}
      <div className="flex gap-2">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask in natural language (e.g., 'Looking for marathon trail shoes under Rs 5000')..."
          className="flex-1 bg-slate-900 border border-slate-700 rounded-xl px-4 py-3 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 focus:ring-1 focus:ring-sky-500"
        />
        <button
          disabled={loading || !query}
          onClick={() => handleStartMission()}
          className="px-6 py-3 bg-sky-600 hover:bg-sky-500 disabled:opacity-50 text-white font-medium rounded-xl text-sm transition flex items-center gap-2 shadow-lg shadow-sky-900/30"
        >
          {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <ArrowRight className="w-4 h-4" />}
          Execute Intent
        </button>
      </div>

      {/* Decision Results */}
      {decision && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Basket & Strategy (2 Cols) */}
          <div className="md:col-span-2 bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-6">
            <div className="flex justify-between items-start">
              <div>
                <span className="text-xs uppercase font-mono tracking-wider px-2.5 py-1 bg-sky-950 text-sky-400 border border-sky-800 rounded-md">
                  Action: {decision.action}
                </span>
                <h3 className="text-lg font-bold text-white mt-2">Proposed Commercial Basket</h3>
              </div>
              <div className="text-right">
                <p className="text-2xl font-black text-white">₹{decision.net_price_inr.toLocaleString()}</p>
                {decision.discount_inr > 0 && (
                  <p className="text-xs text-emerald-400 font-medium">Saved ₹{decision.discount_inr} ({decision.discount_percent}% off)</p>
                )}
              </div>
            </div>

            {/* Explanation */}
            <div className="bg-slate-950/70 border border-slate-800/80 rounded-xl p-4 text-sm text-slate-300">
              <p className="font-semibold text-slate-200 mb-1">Commercial Rationale:</p>
              {decision.explanation}
            </div>

            {/* Itemized Items */}
            <div className="space-y-3">
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Basket Items</p>
              {decision.proposed_items.map((item, idx) => (
                <div key={idx} className="flex justify-between items-center bg-slate-950/50 p-3 rounded-lg border border-slate-800/50">
                  <div>
                    <p className="text-sm font-medium text-white">{item.title}</p>
                    <p className="text-xs text-slate-500 font-mono">SKU: {item.sku}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold text-white">₹{item.unit_price_inr.toLocaleString()}</p>
                    <p className="text-xs text-slate-500">Qty: {item.quantity}</p>
                  </div>
                </div>
              ))}
            </div>

            {/* Actions */}
            <div className="pt-4 border-t border-slate-800 flex justify-between items-center">
              <button
                onClick={() => setDriftSimulated(true)}
                className="text-xs text-amber-400 hover:text-amber-300 flex items-center gap-1.5 transition"
              >
                <AlertTriangle className="w-3.5 h-3.5" />
                Simulate Mid-Flight Inventory Drift
              </button>

              {checkoutSuccess ? (
                <div className="flex items-center gap-2 text-emerald-400 font-semibold text-sm">
                  <ShieldCheck className="w-5 h-5" />
                  Order Paid via Razorpay Test Mode!
                </div>
              ) : (
                <button
                  onClick={handleCheckout}
                  disabled={loading || decision.status !== "APPROVED"}
                  className="px-6 py-2.5 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-medium rounded-xl text-sm transition flex items-center gap-2 shadow-lg shadow-emerald-950"
                >
                  <ShoppingCart className="w-4 h-4" />
                  Pay with Razorpay Test Mode
                </button>
              )}
            </div>
          </div>

          {/* Deterministic Financial Gate Inspector (1 Col) */}
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-4">
            <div className="flex items-center gap-2 border-b border-slate-800 pb-3">
              <ShieldCheck className="w-5 h-5 text-emerald-400" />
              <h3 className="font-bold text-white text-sm">Deterministic Safety Gate</h3>
            </div>

            <div className="space-y-3 text-xs">
              <div className="flex justify-between py-1 border-b border-slate-800/50">
                <span className="text-slate-400">Realized Margin:</span>
                <span className="font-mono font-bold text-emerald-400">{decision.margin_percent}%</span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800/50">
                <span className="text-slate-400">Discount Applied:</span>
                <span className="font-mono text-slate-200">{decision.discount_percent}%</span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-800/50">
                <span className="text-slate-400">Gate Verification:</span>
                <span className={`font-bold ${decision.status === "APPROVED" ? "text-emerald-400" : "text-rose-400"}`}>
                  {decision.status}
                </span>
              </div>
            </div>

            <div className="space-y-2 pt-2">
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Gate Check Log</p>
              {decision.checks.map((chk, idx) => (
                <div key={idx} className="flex justify-between items-center text-xs bg-slate-950 p-2 rounded border border-slate-800">
                  <span className="text-slate-300 font-mono">{chk.check_name}</span>
                  <span className={`font-bold ${chk.passed ? "text-emerald-400" : "text-rose-400"}`}>
                    {chk.passed ? "PASS" : "FAIL"}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
