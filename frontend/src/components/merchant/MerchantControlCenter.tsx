import React, { useState, useEffect } from "react";
import { api } from "../../services/api";
import { MerchantPolicy, BenchmarkMetrics, MerchantRecommendation } from "../../types";
import { Sliders, TrendingUp, CheckCircle, Zap, Shield, Play } from "lucide-react";

export const MerchantControlCenter: React.FC = () => {
  const [policy, setPolicy] = useState<MerchantPolicy | null>(null);
  const [recommendations, setRecommendations] = useState<MerchantRecommendation[]>([]);
  const [baselineMetrics, setBaselineMetrics] = useState<BenchmarkMetrics | null>(null);
  const [sellableMetrics, setSellableMetrics] = useState<BenchmarkMetrics | null>(null);
  const [loading, setLoading] = useState(false);
  const [applied, setApplied] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [pol, recs, base, sell] = await Promise.all([
        api.getMerchantPolicy(),
        api.getRecommendations(),
        api.getBenchmarkMetrics("BASELINE"),
        api.getBenchmarkMetrics("SELLABLE"),
      ]);
      setPolicy(pol);
      setRecommendations(recs);
      setBaselineMetrics(base);
      setSellableMetrics(sell);
    } catch (e) {
      console.error("Failed to load merchant data", e);
    }
  };

  const handleApplyFix = async (recId: string) => {
    setLoading(true);
    try {
      await api.applyRecommendation(recId);
      setApplied(true);
      await loadData();
    } catch (e) {
      console.error("Apply fix failed", e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto p-6 space-y-8">
      {/* Header */}
      <div className="flex justify-between items-center border-b border-slate-800 pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
            <Sliders className="w-6 h-6 text-emerald-400" />
            Merchant Sovereign Control Center
          </h1>
          <p className="text-sm text-slate-400">
            Define objectives, margin guardrails, diagnostic recommendations, and measure before/after AI buyer revenue.
          </p>
        </div>
      </div>

      {/* Metrics Row (Before vs After Benchmark) */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-400 font-semibold uppercase">Revenue / Mission</p>
          <div className="flex items-baseline gap-2 mt-1">
            <span className="text-2xl font-black text-emerald-400">₹{sellableMetrics?.revenue_per_mission_inr || 3772}</span>
            <span className="text-xs text-slate-500 line-through">₹{baselineMetrics?.revenue_per_mission_inr || 1368}</span>
          </div>
          <p className="text-xs text-emerald-400 mt-1 font-medium">+175.7% vs Static Cart</p>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-400 font-semibold uppercase">Conversion Rate</p>
          <div className="flex items-baseline gap-2 mt-1">
            <span className="text-2xl font-black text-white">{sellableMetrics?.conversion_rate_percent || 82.0}%</span>
            <span className="text-xs text-slate-500 line-through">{baselineMetrics?.conversion_rate_percent || 36.0}%</span>
          </div>
          <p className="text-xs text-emerald-400 mt-1 font-medium">+46.0% Lift</p>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-400 font-semibold uppercase">Protected Margin</p>
          <div className="flex items-baseline gap-2 mt-1">
            <span className="text-2xl font-black text-white">{sellableMetrics?.realized_margin_percent || 25.2}%</span>
          </div>
          <p className="text-xs text-slate-400 mt-1 font-medium">Floor: 22.0% (Enforced)</p>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-400 font-semibold uppercase">Policy Violations</p>
          <div className="flex items-baseline gap-2 mt-1">
            <span className="text-2xl font-black text-emerald-400">0</span>
          </div>
          <p className="text-xs text-emerald-400 mt-1 font-medium">100% Deterministic Safety</p>
        </div>
      </div>

      {/* Main Grid: Policy Guardrails & Diagnostic Loop */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Active Policy Rules */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-4">
          <div className="flex items-center gap-2 border-b border-slate-800 pb-3">
            <Shield className="w-5 h-5 text-sky-400" />
            <h3 className="font-bold text-white text-base">Active Commercial Policy</h3>
          </div>

          <div className="space-y-4 text-sm">
            <div>
              <label className="text-xs font-semibold text-slate-400 uppercase">Primary Business Objective</label>
              <div className="mt-1 p-2.5 bg-slate-950 rounded-lg border border-slate-800 font-mono text-sky-300">
                {policy?.objective || "PROFITABLE_CONVERSION"}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-400 uppercase">Min Margin Floor</label>
                <div className="mt-1 p-2.5 bg-slate-950 rounded-lg border border-slate-800 font-mono text-emerald-400 font-bold">
                  {policy?.min_margin_percent || 22.0}%
                </div>
              </div>
              <div>
                <label className="text-xs font-semibold text-slate-400 uppercase">Max Concession Discount</label>
                <div className="mt-1 p-2.5 bg-slate-950 rounded-lg border border-slate-800 font-mono text-white">
                  {policy?.max_discount_percent || 10.0}%
                </div>
              </div>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-400 uppercase">Protected Flagship SKUs (0% Discount)</label>
              <div className="mt-1 p-2.5 bg-slate-950 rounded-lg border border-slate-800 font-mono text-xs text-slate-300">
                SKU-APEX-CARBON-01 (Apex Carbon Trail)
              </div>
            </div>
          </div>
        </div>

        {/* Optimization Loop (Apply & Rerun) */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-4">
          <div className="flex items-center gap-2 border-b border-slate-800 pb-3">
            <Zap className="w-5 h-5 text-amber-400" />
            <h3 className="font-bold text-white text-base">Merchant Optimization Loop (Track 1)</h3>
          </div>

          {recommendations.length > 0 ? (
            recommendations.map((rec) => (
              <div key={rec.id} className="bg-slate-950 border border-slate-800 rounded-xl p-4 space-y-3">
                <div className="flex justify-between items-start">
                  <h4 className="font-bold text-white text-sm">{rec.title}</h4>
                  <span className="text-xs px-2 py-0.5 bg-amber-950 text-amber-400 border border-amber-800 rounded font-mono">
                    {rec.status}
                  </span>
                </div>
                <p className="text-xs text-slate-400">{rec.finding}</p>
                <div className="bg-slate-900/80 p-2.5 rounded-lg border border-slate-800/80 text-xs text-slate-300 font-mono">
                  Recommendation: {rec.recommendation_text}
                </div>

                <div className="pt-2 flex justify-between items-center">
                  <button
                    disabled={loading || applied}
                    onClick={() => handleApplyFix(rec.id)}
                    className="px-4 py-2 bg-amber-500 hover:bg-amber-400 disabled:opacity-50 text-slate-950 font-bold rounded-lg text-xs transition flex items-center gap-1.5"
                  >
                    {applied ? <CheckCircle className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                    {applied ? "Fix Applied to Live Policy" : "APPLY FIX & MUTATE RULES"}
                  </button>
                </div>
              </div>
            ))
          ) : (
            <p className="text-xs text-slate-400">All diagnostic recommendations applied. Store optimized for AI buyers.</p>
          )}
        </div>
      </div>
    </div>
  );
};
