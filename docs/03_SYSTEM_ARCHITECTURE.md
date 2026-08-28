# 03. SYSTEM ARCHITECTURE: SELLABLE

## 1. High-Level Architecture Diagram

```
+----------------------------------------------------------------------------------------------------+
|                                           FRONTEND (React + Vite + Tailwind)                       |
|   +---------------------------------------+             +--------------------------------------+   |
|   |         AI Buyer Experience           |             |       Merchant Control Center        |   |
|   | (Voice/Text, Basket, Checkout, Trace) |             | (Policy, Diagnostics, Apply & Rerun) |   |
|   +---------------------------------------+             +--------------------------------------+   |
+----------------------------------------------------------------------------------------------------+
                                      ▲                                     ▲
                                      │ REST API / JSON                     │
                                      ▼                                     ▼
+----------------------------------------------------------------------------------------------------+
|                                     BACKEND (FastAPI Modular Monolith)                             |
|                                                                                                    |
|   +--------------------------+  +--------------------------+  +--------------------------------+   |
|   |       API Router         |  |   Core Services Layer    |  |     AI Provider Abstraction    |   |
|   |  - /intent    - /orders  |  |  - Buyer & Session       |  |  - Mock Provider (Local/Fast)  |   |
|   |  - /decisions - /policy  |  |  - Catalog & Inventory   |  |  - OpenAI / Gemini / Groq      |   |
|   |  - /audit     - /bench   |  |  - Merchant & Policy     |  |  - Structured Prompt Engine    |   |
|   +--------------------------+  +--------------------------+  +--------------------------------+   |
|                                              │                                                     |
|                                              ▼                                                     |
|                        +------------------------------------------+                                |
|                        |        COMMERCIAL DECISION ENGINE        |                                |
|                        |  - Strategy Proposal (LLM Assisted)      |                                |
|                        |  - Bundling & Substitution Generator     |                                |
|                        +------------------------------------------+                                |
|                                              │                                                     |
|                                              ▼                                                     |
|                        +------------------------------------------+                                |
|                        |       DETERMINISTIC FINANCIAL GATE       |                                |
|                        |  - Budget Check   - Margin Math Check    |                                |
|                        |  - Stock Check    - Discount Boundary    |                                |
|                        |  - Drift Verifier - Policy Invariants    |                                |
|                        +------------------------------------------+                                |
|                                              │                                                     |
|                                              ▼                                                     |
|                        +------------------------------------------+                                |
|                        |        RAZORPAY ADAPTER / CLIENT         |                                |
|                        |  - Orders API     - Payment Verifier     |                                |
|                        |  - Signature Auth - Webhook Dispatcher   |                                |
|                        +------------------------------------------+                                |
|                                              │                                                     |
|                                              ▼                                                     |
|   +--------------------------------------------------------------------------------------------+   |
|   |                                DATA & AUDIT PERSISTENCE                                    |   |
|   |   - SQLAlchemy 2.0 (Async/Sync)  - SQLite (Dev/Demo) / PostgreSQL (Prod)                   |   |
|   |   - Immutable Append-Only Audit Stream                                                     |   |
|   +--------------------------------------------------------------------------------------------+   |
+----------------------------------------------------------------------------------------------------+
                                      ▲
                                      │ Invoked directly / CI
                                      ▼
+----------------------------------------------------------------------------------------------------+
|                                    BENCHMARK & SIMULATION SUITE                                    |
|   - Synthetic Buyer Missions   - Baseline vs SELLABLE Runner   - Revenue & Margin Evaluators       |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Core Service Boundaries

| Service | Primary Responsibility | Hard Rules |
| :--- | :--- | :--- |
| **BuyerService** | Manages buyer identity, conversational shopping sessions, and intent storage. | Stateless business logic; references DB session. |
| **CatalogService** | Queries products, variants, real-time inventory counts, and delivery constraints. | Single source of truth for current prices and stock. |
| **PolicyService** | Compiles natural-language rules into structured policies and evaluates constraints. | Evaluates deterministically against product cost/price. |
| **DecisionEngine** | Synthesizes buyer intent, catalog, and policy into a commercial proposal. | Proposes only; cannot commit financial transactions. |
| **FinancialGate** | Executes deterministic safety checks (budget, margin, inventory, discounts). | **Zero LLM authority**. Blocks execution if any rule fails. |
| **RazorpayAdapter** | Connects to official Razorpay Test Mode REST APIs. | Only invoked *after* passing the Financial Gate. |
| **AuditService** | Records chronological immutable events across all operations. | Non-blocking, structured JSON event logging. |
| **BenchmarkEngine**| Runs reproducible simulations across merchant scenarios to evaluate revenue uplift.| Isolated execution; zero real-money API calls. |

---

## 3. Data Flow & Transaction Lifecycle

1. **Intent Arrival**: AI Buyer posts natural language requirements $\rightarrow$ `BuyerService` calls `AIProvider` to extract structured `BuyerIntent`.
2. **Strategy Generation**: `DecisionEngine` evaluates active `MerchantPolicy` and catalog items $\rightarrow$ generates `DecisionProposal` (`action="BUNDLE"`, items, prices, concessions).
3. **Deterministic Gating**: `FinancialGate` queries live `CatalogService` for real-time stock/cost $\rightarrow$ calculates exact margin $\%$ and budget limits $\rightarrow$ returns `GateResult(approved=True/False)`.
4. **Order Creation**: If approved $\rightarrow$ `RazorpayAdapter` calls Razorpay Orders API (`POST /v1/orders`) $\rightarrow$ returns `razorpay_order_id`.
5. **Drift Detection (Hero Failure)**: If catalog price/inventory changed prior to checkout $\rightarrow$ Gate blocks order $\rightarrow$ emits `DECISION_REJECTED` audit $\rightarrow$ triggers automatic replanning.
6. **Payment & Settlement**: Buyer completes payment $\rightarrow$ Razorpay webhook or client verification verifies signature $\rightarrow$ order transitions to `PAID`.
7. **Audit Trail**: Every milestone emits a structured `AuditEvent`.
