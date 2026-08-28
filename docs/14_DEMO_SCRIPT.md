# 14. DEMO SCRIPT (5-MINUTE SEQUENCE): SELLABLE

## Track 1: Razorpay AI Buildathon 2026

### Minute 0:00 – 1:00 | The Problem & The Merchant Setup
1. **Open Merchant Control Center** (`http://localhost:5173/merchant`).
2. Show active policy:
   - Primary Objective: `PROFITABLE_CONVERSION`
   - Hard Margin Floor: `22.0%`
   - Max Discount: `10.0%`
   - Flagship item "Apex Carbon Trail" marked as protected (0% discount).
3. Explain: *"Traditional carts bounce AI buyers when exact items are out of stock or over budget. Un-gated AI bots hallucinate discounts and destroy margins. SELLABLE solves both."*

---

### Minute 1:00 – 2:30 | The AI Buyer Experience & Deterministic Decision
1. **Switch to Buyer View** (`http://localhost:5173/buyer`).
2. Input prompt (Text or Voice):
   > *"I need lightweight trail running shoes size 10 under Rs 4,500 with moisture-wicking socks."*
3. Show SELLABLE Decision Engine in action:
   - Identifies requested flagship shoe is ₹5,000 (above budget).
   - Generates **`BUNDLE`** strategy: Proposes compatible "Swift Trail Runner" (₹3,800) + "Merino Performance Socks" (₹600) with a 5% bundle discount = **₹4,180 net**.
4. **Open Decision Inspector**:
   - Show live gate breakdown: Budget Check (₹4,180 $\le$ ₹4,500: **PASS**), Margin Check (24.8% $\ge$ 22.0%: **PASS**), Stock Check (**PASS**).
   - Point to Razorpay Test Mode button.

---

### Minute 2:30 – 3:30 | Hero Failure: Inventory & Price Drift Handled Gracefully
1. Click **"Simulate Inventory Drift"** (simulates another customer buying the last pair of Swift Trail Runners).
2. Click **"Checkout with Razorpay"**.
3. **Show Instant Drift Interception**:
   - Deterministic Gate catches stock = 0 at the atomic verification moment.
   - Screen displays clear explanation: *"Selected variant was just claimed by another buyer. Replanning alternative."*
4. **Show Automatic Replanning**:
   - Decision Engine automatically substitutes "Terra Grip Pro" (₹4,000) within same budget and margin constraints.
   - Gate re-verifies $\rightarrow$ **PASS** $\rightarrow$ Razorpay Test Mode checkout successfully opens.

---

### Minute 3:30 – 4:30 | Merchant Optimization Loop (Apply & Rerun)
1. **Switch back to Merchant Control Center** $\rightarrow$ **"Diagnostics & Benchmark"** tab.
2. Review diagnostic finding:
   > *"Diagnostic: 12 missions failed due to missing bundle rules for Athletic Apparel."*
3. Click **`APPLY FIX`**:
   - System updates merchant policy and bundle rules in the database in real-time.
4. Click **`RE-RUN BENCHMARK`**:
   - Executes the 50-scenario benchmark suite.
   - Live **Before vs After** metric cards update:
     - Revenue / Mission: ₹1,420 $\rightarrow$ **₹2,840 (+100%)**
     - Conversion: 34% $\rightarrow$ **72%**
     - Margin: Protected at **25.2%**.

---

### Minute 4:30 – 5:00 | Audit Trail & Conclusion
1. Open **Audit Drawer**:
   - Point out end-to-end timeline (`INTENT` $\rightarrow$ `PROPOSAL` $\rightarrow$ `DRIFT_DETECTED` $\rightarrow$ `REPLAN` $\rightarrow$ `RAZORPAY_ORDER` $\rightarrow$ `MERCHANT_FIX`).
2. Closing statement:
   > *"SELLABLE makes merchants transactable and profitable for the AI buyer era. LLM proposes, Code disposes, Razorpay executes."*
