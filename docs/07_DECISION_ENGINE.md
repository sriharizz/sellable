# 07. DECISION ENGINE & FINANCIAL GATES: SELLABLE

## 1. Commercial Decision Lifecycle

The Decision Engine translates buyer intent into concrete, profitable, and policy-compliant commercial actions.

```
Buyer Intent + Merchant Policy + Live Catalog/Inventory
                      │
                      ▼
        [1. Candidate Strategy Selection]
   (PROCEED, BUNDLE, SUBSTITUTE, CONCESSION, REJECT)
                      │
                      ▼
        [2. Decision Proposal Generation]
                      │
                      ▼
       [3. Deterministic Financial Gate]
  ┌───────────────────────────────────────────────┐
  │ - Live Inventory Verification                 │
  │ - Live Price & Cost Reconciliation            │
  │ - Strict Margin Calculation: (P - C) / P      │
  │ - Buyer Budget Compliance: Total <= Budget    │
  │ - Discount Floor & Ceiling Compliance         │
  │ - Protected SKU Immunity Check                │
  └───────────────────────────────────────────────┘
                      │
             ┌────────┴────────┐
         [PASSED]          [FAILED]
             │                 │
             ▼                 ▼
     Razorpay Order     Reject & Replan
```

---

## 2. Decision Actions

1. **`PROCEED`**: The requested SKU directly matches buyer preferences, is in stock, and satisfies all margin constraints.
2. **`BUNDLE`**: Proposes a primary product + complementary product with a bounded bundle incentive, increasing AOV while protecting basket margin.
3. **`SUBSTITUTE`**: When requested item is out of stock or out of budget, proposes a verified equivalent in-stock alternative.
4. **`RECONFIGURE`**: Adjusts quantity, size, or variant attributes to fit budget or inventory limits.
5. **`BOUNDED_CONCESSION`**: Grants a small, policy-bounded price concession (e.g. 5%) to close an otherwise hesitant buyer.
6. **`REJECT`**: Buyer constraints are mathematically irreconcilable with merchant margin/budget rules (e.g. demanding 70% discount on protected luxury item).

---

## 3. The Deterministic Financial Gate (Mathematical Rules)

The financial gate evaluates proposals using purely deterministic Python code without LLM involvement:

### Equation 1: Total Realized Price & Cost
$$\text{Gross Total} = \sum_{i} (\text{item\_price}_i \times \text{qty}_i)$$
$$\text{Discount Amount} = \text{Gross Total} \times \left(\frac{\text{discount\_percent}}{100}\right)$$
$$\text{Net Price} = \text{Gross Total} - \text{Discount Amount}$$
$$\text{Total Cost} = \sum_{i} (\text{item\_cost}_i \times \text{qty}_i)$$

### Equation 2: Margin Check
$$\text{Realized Margin \%} = \frac{\text{Net Price} - \text{Total Cost}}{\text{Net Price}} \times 100$$
$$\text{Gate Passed} \iff \text{Realized Margin \%} \ge \text{Policy.min\_margin\_percent}$$

### Equation 3: Budget Check
$$\text{Gate Passed} \iff \text{Net Price} \le \text{BuyerIntent.max\_budget\_inr}$$

### Equation 4: Stock Check
$$\forall i \in \text{Items}: \text{Live Available Units}_i \ge \text{Requested Qty}_i$$

---

## 4. Rejection & Replanning Flow
When the gate encounters a violation:
1. Emits a `GateResult(approved=False, failed_checks=[...], drift_detected=bool)`.
2. Appends `DECISION_REJECTED` event to the audit trail with exact failure numbers.
3. Feeds failure reasons back to the Decision Engine to synthesize an alternative compliant basket.
