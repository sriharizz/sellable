export type DecisionAction =
  | "PROCEED"
  | "BUNDLE"
  | "SUBSTITUTE"
  | "RECONFIGURE"
  | "BOUNDED_CONCESSION"
  | "REJECT";

export interface ProposedItem {
  variant_id: string;
  sku: string;
  title: string;
  unit_price_inr: number;
  unit_cost_inr: number;
  quantity: number;
}

export interface DecisionCheck {
  check_name: string;
  passed: boolean;
  details: Record<string, any>;
}

export interface DecisionResponse {
  id: string;
  session_id: string;
  action: DecisionAction;
  status: string;
  proposed_items: ProposedItem[];
  gross_total_inr: number;
  discount_inr: number;
  net_price_inr: number;
  total_cost_inr: number;
  margin_percent: number;
  discount_percent: number;
  reason_codes: string[];
  explanation: string;
  checks: DecisionCheck[];
  created_at: string;
}

export interface MerchantPolicy {
  id: string;
  merchant_id: string;
  objective: string;
  min_margin_percent: number;
  max_discount_percent: number;
  never_exceed_buyer_budget: boolean;
  prefer_in_stock: boolean;
  prefer_bundles: boolean;
  protected_products: string[];
  bundle_rules: any[];
}

export interface BenchmarkMetrics {
  mode: string;
  total_missions: number;
  completed_transactions: number;
  conversion_rate_percent: number;
  total_revenue_inr: number;
  total_profit_inr: number;
  average_aov_inr: number;
  realized_margin_percent: number;
  revenue_per_mission_inr: number;
  policy_violations_count: number;
  rescued_missions_count: number;
}

export interface MerchantRecommendation {
  id: string;
  merchant_id: string;
  title: string;
  finding: string;
  recommendation_text: string;
  action_payload: Record<string, any>;
  status: "PENDING" | "APPLIED" | "DISMISSED";
}

export interface AuditEvent {
  id: string;
  session_id?: string;
  actor: string;
  event_type: string;
  entity_id?: string;
  payload: Record<string, any>;
  created_at: string;
}
