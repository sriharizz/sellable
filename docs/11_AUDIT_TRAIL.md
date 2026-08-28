# 11. AUDIT TRAIL SPECIFICATION: SELLABLE

## 1. Audit Philosophy
Every commercial state transition, gate check, agent proposal, and financial transaction creates an immutable, append-only `AuditEvent` record. The audit trail satisfies the Track 1 mandate: **"Every money action explainable, bounded and gated."**

---

## 2. Audit Event Taxonomy

| Event Type | Actor | Description | Key Payload Data |
| :--- | :--- | :--- | :--- |
| `BUYER_INTENT_RECEIVED` | `BUYER` | Raw natural language query received. | Query text, user ID, session ID |
| `INTENT_RESOLVED` | `AGENT` | Structured intent extracted by AI. | Target categories, budget, constraints |
| `POLICY_LOADED` | `SYSTEM` | Active merchant policy attached. | Merchant ID, objective, min margin % |
| `PRODUCTS_EVALUATED` | `AGENT` | Candidate catalog items retrieved. | Candidate SKU list, price points |
| `DECISION_PROPOSED` | `AGENT` | Strategy generated. | Action (`BUNDLE`, `SUBSTITUTE`), items, discounts |
| `POLICY_CHECKED` | `GATE` | Deterministic gate evaluated proposal. | Math breakdown, check results (`PASS`/`FAIL`) |
| `DRIFT_DETECTED` | `GATE` | Price or stock changed between proposal and execution. | Expected vs Live price/stock delta |
| `DECISION_REJECTED` | `GATE` | Proposal blocked due to gate failure. | Specific violation reason codes |
| `REPLAN_STARTED` | `AGENT` | Replanning alternative basket. | Rejection reason, constraint feedback |
| `NEW_DECISION_PROPOSED`| `AGENT` | Replanned basket generated. | Updated SKU list and totals |
| `RAZORPAY_ORDER_CREATED`| `RAZORPAY` | Order registered on Razorpay Test API. | `razorpay_order_id`, amount in paise |
| `PAYMENT_CONFIRMED` | `RAZORPAY` | Payment verified and signature matched. | `razorpay_payment_id`, status |
| `BENCHMARK_RECORDED` | `SYSTEM` | Simulation metric run saved. | Scenario ID, revenue, margin % |
| `MERCHANT_FIX_APPLIED` | `MERCHANT` | Merchant applied optimization fix. | Recommendation ID, mutation diff |

---

## 3. Audit Event JSON Schema

```json
{
  "id": "aud_01J6XYZ89ABCDEF",
  "session_id": "sess_8812b",
  "actor": "GATE",
  "event_type": "POLICY_CHECKED",
  "entity_id": "dec_7fa91c",
  "payload": {
    "gross_total_inr": 5400.0,
    "discount_inr": 400.0,
    "net_price_inr": 5000.0,
    "total_cost_inr": 3750.0,
    "calculated_margin_percent": 25.0,
    "required_min_margin_percent": 22.0,
    "buyer_budget_inr": 5000.0,
    "checks": [
      {"name": "BUDGET", "passed": true},
      {"name": "INVENTORY", "passed": true},
      {"name": "MARGIN", "passed": true},
      {"name": "DISCOUNT", "passed": true}
    ],
    "gate_approved": true
  },
  "created_at": "2026-08-28T14:45:00.123456Z"
}
```
