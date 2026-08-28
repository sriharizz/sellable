# 10. HERO FAILURE & GRACEFUL RECOVERY: SELLABLE

## 1. Hero Failure Scenario: Real-Time Inventory / Price Drift

### 1.1 The Vulnerability in Naive AI Commerce
In standard agentic commerce workflows, an AI agent negotiates a basket with a customer based on catalog state at timestamp $T_0$. If another customer purchases the remaining stock or the merchant updates pricing at timestamp $T_1$, an un-gated agent will attempt to execute the original agreement at $T_2$, resulting in unfulfillable orders, negative margin transactions, or silent gateway failures.

### 1.2 The SELLABLE Detection & Recovery Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Buyer as AI Buyer / Customer
    participant Agent as SELLABLE Decision Engine
    participant Gate as Deterministic Financial Gate
    participant Catalog as Live Catalog & Inventory DB
    participant Razorpay as Razorpay Test Mode

    Buyer->>Agent: "I want the Pro Runner Shoes in Navy (Size 10) for under Rs 5,000"
    Agent->>Catalog: Check stock & price (Stock=2, Price=Rs 4,800)
    Agent-->>Buyer: Proposes Basket [Pro Runner Navy Size 10 @ Rs 4,800]
    
    Note over Catalog: SIMULATED DRIFT: Flash sale ends (Price -> Rs 5,400)<br/>OR last pair sold (Stock -> 0)
    
    Buyer->>Gate: Click "Pay / Confirm Order"
    Gate->>Catalog: Re-read atomic real-time price and stock
    Gate-->>Gate: DETECT DRIFT: Price Rs 5,400 > Buyer Budget Rs 5,000 OR Stock=0
    Gate-->>Agent: GateResult(Approved=False, drift_detected=True)
    
    Note over Agent: REPLANNING INITIATED
    Agent->>Catalog: Query compliant in-stock substitutes
    Agent->>Gate: Verify Substitute [Pro Runner Grey Size 10 @ Rs 4,800, Stock=5]
    Gate-->>Gate: All checks passed (Budget OK, Stock OK, Margin 26% OK)
    
    Agent-->>Buyer: "The Navy variant was just claimed. We replaced it with Grey (identical specs & price)."
    Gate->>Razorpay: Create Order & Proceed to Payment
    Razorpay-->>Buyer: Transaction Successful
```

---

## 2. Automated Test Verification
The hero failure is verified by automated integration test:
`backend/tests/failure_scenarios/test_inventory_price_drift.py`

### Test Assertions:
1. Initial proposal generates valid basket.
2. Direct DB mutation modifies price or inventory count.
3. Call to checkout triggers `PriceInventoryDriftError` inside `FinancialGate`.
4. System emits `DRIFT_DETECTED` and `DECISION_REJECTED` audit logs.
5. Replanner returns alternative compliant SKU.
6. Second gate check passes and Razorpay order ID is generated.
