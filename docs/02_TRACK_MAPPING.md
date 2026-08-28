# 02. TRACK MAPPING: Razorpay AI Buildathon 2026 (Track 1)

This document maps every official requirement of **Track 1: AI Growth & Agentic Commerce** to SELLABLE's concrete implementation, verification evidence, and automated tests.

---

## 1. Track Objective Mapping

### Requirement 1: "Grow the merchant's revenue, and make them sellable to AI buyers"
- **SELLABLE Implementation**:
  - Exposes an agent-readable catalog and structured intent API.
  - Implements an adaptive decision engine that prevents basket abandonment through policy-governed bundling, compatible substitutions, and bounded concessions.
- **Evidence / Demo**:
  - Benchmark Suite demonstrates statistically significant uplift in Revenue Per Qualified Buyer Mission against traditional static carts.
- **Automated Tests**:
  - `benchmark/tests/test_benchmark_metrics.py`
  - `backend/tests/decision/test_bundling_strategy.py`

### Requirement 2: "Every money action explainable, bounded and gated"
- **SELLABLE Implementation**:
  - **Explainability**: Every decision returns structured `reason_codes` and `policy_checks` detailing why an item or discount was selected.
  - **Boundedness**: Merchant policy sets mathematical bounds (`min_margin_percent`, `max_discount_percent`, `buyer_budget`).
  - **Gated**: Deterministic Python execution gate validates all totals, margins, and stock before contacting Razorpay APIs.
- **Evidence / Demo**:
  - Decision Inspector UI displays real-time breakdown of all gate checks passed/failed with complete mathematical breakdown.
- **Automated Tests**:
  - `backend/tests/policy/test_margin_gate.py`
  - `backend/tests/policy/test_budget_gate.py`
  - `backend/tests/policy/test_discount_gate.py`

### Requirement 3: "Show the audit trail"
- **SELLABLE Implementation**:
  - Append-only `AuditEvent` model recording chronological transitions: `BUYER_INTENT_RECEIVED` $\rightarrow$ `DECISION_PROPOSED` $\rightarrow$ `GATE_VALIDATED` $\rightarrow$ `RAZORPAY_ORDER_CREATED` $\rightarrow$ `PAYMENT_CONFIRMED`.
- **Evidence / Demo**:
  - Audit Trail Drawer in the Merchant Control Center and `/api/v1/audit` endpoint.
- **Automated Tests**:
  - `backend/tests/unit/test_audit_service.py`

### Requirement 4: "One failure handled gracefully"
- **SELLABLE Implementation**:
  - **Hero Failure: Selected Inventory / Price Drift**. When catalog price changes or stock drops after proposal but before checkout, the gate blocks execution, logs the drift, prompts the decision engine to replan a compliant alternative, and successfully completes checkout.
- **Evidence / Demo**:
  - Live interactive demo button "Simulate Price/Inventory Drift" triggers detection, shows visual rejection alert, replans new basket, and succeeds.
- **Automated Tests**:
  - `backend/tests/failure_scenarios/test_inventory_price_drift.py`

### Requirement 5: "Merchant-side opportunity detection & rerun loop"
- **SELLABLE Implementation**:
  - Benchmark runner flags systematic losses (e.g. missing metadata or sub-optimal bundle rules).
  - Merchant clicks `APPLY FIX` to update live DB configuration.
  - Reruns the exact same scenario dataset to show before/after revenue, conversion, and margin deltas.
- **Evidence / Demo**:
  - Merchant Control Center "Optimization Loop" tab with Before/After delta comparison cards.
- **Automated Tests**:
  - `backend/tests/unit/test_recommendation_service.py`
  - `benchmark/tests/test_rerun_comparison.py`
