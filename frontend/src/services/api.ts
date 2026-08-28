import {
  DecisionResponse,
  MerchantPolicy,
  BenchmarkMetrics,
  MerchantRecommendation,
  AuditEvent,
} from "../types";

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

export const api = {
  async createSession(merchantId: string, buyerName = "AI Buyer"): Promise<{ id: string }> {
    const res = await fetch(`${BASE_URL}/sessions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ merchant_id: merchantId, buyer_name: buyerName }),
    });
    return res.json();
  },

  async submitIntent(sessionId: string, rawQuery: string): Promise<DecisionResponse> {
    const res = await fetch(`${BASE_URL}/sessions/${sessionId}/intent`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, raw_query: rawQuery }),
    });
    return res.json();
  },

  async createRazorpayOrder(sessionId: string, decisionId: string): Promise<{ razorpay_order_id: string; id: string }> {
    const res = await fetch(`${BASE_URL}/orders`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, decision_id: decisionId }),
    });
    return res.json();
  },

  async getMerchantPolicy(): Promise<MerchantPolicy> {
    const res = await fetch(`${BASE_URL}/merchants/me/policy`);
    return res.json();
  },

  async updateMerchantPolicy(policy: Partial<MerchantPolicy>): Promise<MerchantPolicy> {
    const res = await fetch(`${BASE_URL}/merchants/me/policy`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(policy),
    });
    return res.json();
  },

  async getRecommendations(): Promise<MerchantRecommendation[]> {
    const res = await fetch(`${BASE_URL}/recommendations`);
    return res.json();
  },

  async applyRecommendation(recId: string): Promise<any> {
    const res = await fetch(`${BASE_URL}/recommendations/${recId}/apply`, {
      method: "POST",
    });
    return res.json();
  },

  async getBenchmarkMetrics(mode: "BASELINE" | "SELLABLE"): Promise<BenchmarkMetrics> {
    const res = await fetch(`${BASE_URL}/benchmark/latest?mode=${mode}`);
    return res.json();
  },

  async getAuditEvents(sessionId?: string): Promise<AuditEvent[]> {
    const url = sessionId ? `${BASE_URL}/audit?session_id=${sessionId}` : `${BASE_URL}/audit`;
    const res = await fetch(url);
    return res.json();
  },
};
