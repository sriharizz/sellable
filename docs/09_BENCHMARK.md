# 09. BENCHMARK SUITE & EVALUATION METHODOLOGY: SELLABLE

## 1. Benchmark Purpose
The benchmark engine proves that SELLABLE directly increases merchant revenue from AI buyers compared to standard e-commerce carts, while strictly maintaining merchant margins and constraint compliance.

---

## 2. Benchmark Architecture

```
                 [ Benchmark Scenarios Dataset ]
                 (50 Versioned AI-Buyer Missions)
                                │
             ┌──────────────────┴──────────────────┐
             ▼                                     ▼
    [ BASELINE ENGINE ]                   [ SELLABLE ENGINE ]
(Static cart, no bundling,            (Adaptive commercial layer,
 strict exact-SKU match)               bundling, substitution, gates)
             │                                     │
             ▼                                     ▼
     Baseline Outcomes                     SELLABLE Outcomes
             └──────────────────┬──────────────────┘
                                ▼
                     [ EVALUATION ENGINE ]
      ├── Revenue per Qualified Buyer Mission (Primary)
      ├── Profitable Conversion Rate (%)
      ├── Average Order Value (AOV in INR)
      ├── Realized Profit Margin (%)
      ├── Policy Violation Rate (Must be 0.0%)
      └── Rescued Abandoned Missions Count
                                │
                                ▼
             [ Output: JSON + CSV + Markdown Report ]
```

---

## 3. Core Evaluation Metrics

| Metric | Definition | Baseline Expectation | SELLABLE Target |
| :--- | :--- | :--- | :--- |
| **Revenue / Mission** | Total realized revenue / Total buyer missions | ₹1,200 – ₹1,600 | **₹2,400 – ₹3,200 (+40-80%)** |
| **Conversion Rate** | Successful transactions / Total missions | 30% – 40% | **65% – 85%** |
| **Average Order Value (AOV)**| Total revenue / Total successful orders | ₹3,800 | **₹4,500 – ₹5,200** |
| **Realized Margin** | Total Profit / Total Revenue | 25% | **24% – 28% (Protected)** |
| **Policy Violations** | Gate failures that bypassed into orders | 0.0% | **0.0% (Strictly 0)** |
| **Rescued Missions** | Transactions closed via bundling/substitutions| 0 | **15 – 25 missions** |

---

## 4. Scenario Dataset Composition
Standard benchmark dataset (`benchmark/data/scenarios/standard_50.json`) includes 50 diverse buyer personas:
1. **Direct In-Stock Buyers (20%)**: Standard purchase missions.
2. **Budget-Constrained Buyers (25%)**: Stated budget is 5-15% below flagship item price.
3. **Out-of-Stock / Inventory Bottlenecks (20%)**: Target variant is depleted; tests intelligent substitution.
4. **Multi-Item Intent (20%)**: Buyer seeks multiple items; tests profitable bundling.
5. **Adversarial / Exploitative Buyers (15%)**: Demands 50-80% discounts or prohibited combinations; tests rejection gates.

---

## 5. Anti-Cherry-Picking & Reproducibility Rules
- **Deterministic Seeds**: All synthetic buyer missions and stochastic samplers use fixed RNG seeds (e.g. `seed=42`).
- **No Hardcoded Metrics**: All numbers displayed in UI or reports MUST originate from an active execution run.
- **Isolated Simulation Sandbox**: Benchmark runs execute against in-memory mock transaction adapters—never hitting live Razorpay APIs.
