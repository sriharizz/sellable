# 06. MERCHANT POLICY ENGINE: SELLABLE

## 1. Role of Merchant Policy
Merchant Policy is the sovereign control plane of SELLABLE. It dictates how the AI agent negotiates, constructs bundles, offers concessions, or selects substitutes.

---

## 2. Policy Structure

```json
{
  "merchant_id": "m_urban_stride_01",
  "objective": "PROFITABLE_CONVERSION",
  "min_margin_percent": 22.0,
  "max_discount_percent": 10.0,
  "never_exceed_buyer_budget": true,
  "prefer_in_stock": true,
  "prefer_bundles": true,
  "protected_products": [
    "prod_premium_leather_jacket_01"
  ],
  "bundle_rules": [
    {
      "trigger_category": "Running Shoes",
      "complement_category": "Running Socks",
      "bundle_discount_percent": 8.0,
      "min_combined_margin_percent": 25.0
    }
  ]
}
```

---

## 3. Supported Commercial Objectives

| Objective | Strategy Behavior |
| :--- | :--- |
| **`PROFITABLE_CONVERSION`** | Prioritizes matching buyer constraints and closing the sale while strictly maintaining the minimum margin floor. |
| **`AOV_MAXIMIZATION`** | Actively proposes complementary bundles that increase total order value without violating buyer budget. |
| **`MARGIN_PROTECTION`** | Minimizes discounts ($0\%-3\%$), prioritizes high-margin items, rejects low-margin concessions. |
| **`INVENTORY_CLEARANCE`** | Prioritizes overstocked items with approved discount concessions up to `max_discount_percent`. |

---

## 4. Policy Compilation & Validation Pipeline

1. **Merchant Input**: Merchant types free-form natural language directives:
   > *"I want to maximize order value on our footwear collection. Never drop below 20% margin. Protect our flagship carbon-plated shoes from discounts. Offer up to 10% off if they bundle performance socks."*
2. **AI Compilation**: `AIProvider.compile_merchant_policy()` compiles this text into the structured `MerchantPolicySchema`.
3. **Deterministic Verification**:
   - Verify `min_margin_percent` $> 0\%$ and $< 90\%$.
   - Verify `max_discount_percent` $\le$ allowable business limits.
   - Verify that all `protected_products` and `bundle_rules` reference valid catalog SKUs/categories.
4. **Persistence & Activation**: Policy is saved to DB and marked active, immediately governing subsequent commercial decisions.
