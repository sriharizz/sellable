# 01. PRODUCT REQUIREMENTS: SELLABLE

## 1. Primary Actors
1. **Merchant**: Sets business objectives, configures margin/discount/inventory boundaries, inspects agent performance, and applies automated recommendations.
2. **AI Buyer / Shopper**: Expresses conversational or API-driven purchasing intent, requirements, constraints, and budget.
3. **Razorpay Engine**: Handles order generation, payment processing, signature validation, and financial transaction settlement.

---

## 2. Functional Requirements

### 2.1 Merchant Experience
- **Objective Management**: Merchants can toggle between primary business goals:
  - `PROFITABLE_CONVERSION`: Maximize total completed orders while enforcing target margin floor.
  - `AOV_MAXIMIZATION`: Maximize Average Order Value via complementary bundling.
  - `MARGIN_PROTECTION`: Strict price discipline; minimize discounts.
  - `INVENTORY_CLEARANCE`: Prioritize high-stock or aging items with bounded concessions.
- **Guardrail Configuration**:
  - `min_margin_percent`: Strict global/category margin minimum (e.g. 20%).
  - `max_discount_percent`: Maximum allowable price concession (e.g. 10%).
  - `protected_products`: SKUs exempted from automated discounts or substitutions.
  - `bundle_rules`: Whitelisted item pairings with pre-approved bundle discounts.
- **Merchant Control Center**:
  - Live view of AI buyer traffic, conversion rates, and revenue metrics.
  - Revenue leak diagnostics (e.g., "15 missions failed due to missing delivery data").
  - One-click `APPLY FIX` to mutate catalog/policy configuration.
  - Re-run benchmark to compare **Before vs After** performance.

### 2.2 Buyer Experience
- **Intent Ingestion**:
  - Natural language input via text or optional local voice STT.
  - Extraction of hard constraints (budget, size, deadline) and soft preferences (color, style, brand).
- **Interactive Commercial Feedback**:
  - Transparent basket presentation with itemized prices, discounts, and delivery dates.
  - Clear rationale for proposed bundles or substitutions (e.g. "We replaced Out-of-Stock Item A with Item B which matches 100% of your specs and is within budget").
- **Seamless Checkout**:
  - One-click payment initiation via Razorpay Test Mode modal or mock runner.

### 2.3 Transaction & Gatekeeping Layer
- **LLM / Deterministic Separation**:
  - LLM extracts structured intent and proposes commercial strategies.
  - Python deterministic gate verifies math, checks live inventory in DB, computes actual margins, and checks policy rules.
- **Fail-Safe Gate Checks**:
  1. `CHECK_BUDGET`: Total order price $\le$ buyer stated budget.
  2. `CHECK_INVENTORY`: All items available in requested quantity.
  3. `CHECK_MARGIN`: $(Total Price - Total Cost) / Total Price \ge Min Margin$.
  4. `CHECK_DISCOUNT`: Discount $\%$ $\le$ Max Discount.
  5. `CHECK_POLICY`: No prohibited products or disallowed interventions.
- If ANY gate fails: The proposal is immediately blocked and returned to the decision engine for replanning.

### 2.4 Hero Failure & Recovery Loop
- In the event of mid-flight inventory depletion or price updates between proposal and checkout:
  1. Deterministic gate rejects checkout attempt.
  2. State change is logged in the audit trail.
  3. Decision engine replans an alternative valid basket.
  4. Updated basket is verified and executed without manual human reset.

---

## 3. Non-Functional Requirements
- **Determinism**: Identical benchmark scenarios must yield identical commercial outcomes.
- **Low Latency**: End-to-end intent-to-decision response $< 1.5$ seconds (mock/fast LLM).
- **Auditability**: 100% of state transitions and gate evaluations are appended to an immutable audit log.
- **Security**: No LLM access to raw credentials, zero secret leakage in logs, and mandatory HMAC-SHA256 signature verification on webhooks.
