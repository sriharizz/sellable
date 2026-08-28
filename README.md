# SELLABLE 🛒⚡

**Merchant-Controlled Adaptive AI Commerce Layer**  
*Razorpay AI Buildathon 2026 — Track 1: AI Growth & Agentic Commerce*

---

## 🌟 Executive Summary

**SELLABLE** is a merchant-controlled commercial decision layer that enables merchants to sell profitably and safely to autonomous AI buyers and conversational shoppers.

Instead of building another generic AI shopping chatbot or unconstrained autonomous agent, SELLABLE enforces a foundational architectural principle:

> **LLM Proposes. Code Disposes. Razorpay Executes.**

```
+------------------+     +-----------------------+     +-------------------------+     +-----------------------+
|   AI BUYER       |     |  SELLABLE INTEL       |     |  DETERMINISTIC GATE     |     |  RAZORPAY TEST MODE   |
| Expresses Intent | --> | Strategy & Proposals  | --> | Strict Policy Validation| --> | Orders, Payments,     |
| (Natural Lang)   |     | (LLM + Catalog Index) |     | (Margins, Budget, Stock)|     | Webhooks & Audit Trail|
+------------------+     +-----------------------+     +-------------------------+     +-----------------------+
```

---

## 🚀 Key Features

1. **Merchant-Controlled Policy Engine**: Merchants define primary objectives (`profitable_conversion`, `aov_maximization`, `margin_protection`, `inventory_clearance`), hard constraints (minimum margins, maximum discounts, protected catalogs), and bundle preferences.
2. **Deterministic Financial Safety Gate**: Zero LLM hallucinations in financial execution. Totals, discounts, tax, stock availability, and margin compliance are computed and enforced 100% deterministically in Python.
3. **Razorpay Test Mode Integration**: Official REST integration creating gated orders, verifying signatures, handling webhooks, and recording idempotent payments.
4. **Hero Failure & Graceful Recovery**: Demonstrates real-time price/inventory drift detection between proposal and checkout, automatically blocking violations and replanning compliant baskets.
5. **Auditable Decision Trail**: Complete append-only event stream recording every intent, policy evaluation, gate check, Razorpay payload, and transaction outcome.
6. **Merchant Optimization & Rerun Loop**: Benchmark diagnostics identify merchant-side revenue leaks (e.g. missing metadata, misconfigured bundle rules). Merchants click `APPLY FIX`, configuration mutates, and the exact same benchmark suite reruns to display measurable **Before vs After** revenue deltas.

---

## 📁 Repository Structure

```
SELLABLE/
├── backend/                  # FastAPI backend (Modular Monolith)
│   ├── app/
│   │   ├── api/              # Route handlers & dependencies
│   │   ├── core/             # Configuration, logging, security
│   │   ├── db/               # SQLAlchemy models & sessions
│   │   ├── schemas/          # Pydantic v2 domain schemas
│   │   ├── services/         # Decoupled domain services
│   │   ├── ai/               # Multi-provider LLM abstraction & prompts
│   │   ├── razorpay/         # Dedicated Razorpay adapter
│   │   └── voice/            # Optional STT/TTS abstractions
│   └── tests/                # Pytest suites (unit, policy, gates, drift)
│
├── frontend/                 # React + TypeScript + Vite + Tailwind UI
│   └── src/
│       ├── components/       # Buyer view & Merchant Control Center
│       ├── hooks/            # TanStack Query & state hooks
│       ├── services/         # Typed API clients
│       └── types/            # TypeScript contracts
│
├── benchmark/                # Standalone simulation & evaluation suite
│   ├── data/                 # Versioned catalog & scenario fixtures
│   ├── generators/           # Synthetic buyer mission generator
│   ├── runners/              # Simulation orchestrator
│   ├── evaluators/           # Metric calculators (Revenue/Mission, AOV, Margin)
│   └── run.py                # Benchmark CLI
│
├── scripts/                  # Seed, demo, and test runner scripts
├── docs/                     # Comprehensive architectural documentation (00-18)
├── data/                     # Seed datasets & local SQLite database
├── docker-compose.yml        # Multi-container local orchestration
└── README.md
```

---

## ⚡ Quickstart Guide

### 1. Prerequisites
- **Python 3.11+**
- **Node.js 18+ & npm** (for frontend)
- **Git**

### 2. Clone & Setup Environment
```bash
git clone https://github.com/your-org/sellable.git
cd sellable

# Copy environment variables
cp .env.example .env
```

### 3. Backend Setup
```bash
cd backend
python -m venv .venv

# Windows Powershell
.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
cd ..
```

### 4. Seed Database
```bash
python scripts/seed_database.py
```

### 5. Run Backend Server
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```
*Backend API docs available at: `http://localhost:8000/docs`*

### 6. Run Frontend Application
```bash
cd frontend
npm install
npm run dev
```
*Frontend UI accessible at: `http://localhost:5173`*

---

## 🧪 Testing & Verification

Run the full automated test suite (policy rules, gate validations, Razorpay adapter mocks, hero failure drift):
```bash
python scripts/run_all_tests.py
```

Or run directly via pytest:
```bash
pytest backend/tests/ -v
```

---

## 📊 Running the Benchmark Suite

Execute the reproducible simulation benchmark comparing baseline commerce against SELLABLE:
```bash
python benchmark/run.py --scenarios benchmark/data/scenarios/standard_50.json --mode compare
```

---

## 📚 Technical Documentation

All project documentation resides in the [`/docs`](file:///c:/projects/sellable/docs) directory:
- [00_PROJECT_BRIEF.md](file:///c:/projects/sellable/docs/00_PROJECT_BRIEF.md): Objective, thesis, and non-goals.
- [01_PRODUCT_REQUIREMENTS.md](file:///c:/projects/sellable/docs/01_PRODUCT_REQUIREMENTS.md): User personas and detailed functional specs.
- [02_TRACK_MAPPING.md](file:///c:/projects/sellable/docs/02_TRACK_MAPPING.md): Razorpay Track 1 requirements matrix.
- [03_SYSTEM_ARCHITECTURE.md](file:///c:/projects/sellable/docs/03_SYSTEM_ARCHITECTURE.md): Component diagrams, data flows, and boundaries.
- [04_DATA_MODEL.md](file:///c:/projects/sellable/docs/04_DATA_MODEL.md): Database schemas, relationships, and invariants.
- [05_AI_ARCHITECTURE.md](file:///c:/projects/sellable/docs/05_AI_ARCHITECTURE.md): LLM provider abstraction and structured prompts.
- [06_MERCHANT_POLICY.md](file:///c:/projects/sellable/docs/06_MERCHANT_POLICY.md): Policy compilation and validation specs.
- [07_DECISION_ENGINE.md](file:///c:/projects/sellable/docs/07_DECISION_ENGINE.md): Commercial strategy selector and deterministic gate.
- [08_RAZORPAY_INTEGRATION.md](file:///c:/projects/sellable/docs/08_RAZORPAY_INTEGRATION.md): Order and payment integration in Test Mode.
- [09_BENCHMARK.md](file:///c:/projects/sellable/docs/09_BENCHMARK.md): Benchmark methodology, metrics, and reproducibility rules.
- [10_FAILURE_HANDLING.md](file:///c:/projects/sellable/docs/10_FAILURE_HANDLING.md): Hero failure scenario (inventory/price drift).
- [11_AUDIT_TRAIL.md](file:///c:/projects/sellable/docs/11_AUDIT_TRAIL.md): Audit schema and explainability logging.
- [12_VOICE.md](file:///c:/projects/sellable/docs/12_VOICE.md): Optional local voice integration.
- [13_OPTIONAL_VISION.md](file:///c:/projects/sellable/docs/13_OPTIONAL_VISION.md): Isolated visual evidence and try-on module.
- [14_DEMO_SCRIPT.md](file:///c:/projects/sellable/docs/14_DEMO_SCRIPT.md): Hackathon 5-minute presentation walkthrough.
- [15_GITHUB_RUNBOOK.md](file:///c:/projects/sellable/docs/15_GITHUB_RUNBOOK.md): Clean step-by-step installation runbook.
- [16_ENVIRONMENT.md](file:///c:/projects/sellable/docs/16_ENVIRONMENT.md): Complete environment variable dictionary.
- [17_TESTING.md](file:///c:/projects/sellable/docs/17_TESTING.md): Test plan and coverage requirements.
- [18_BUILD_STATUS.md](file:///c:/projects/sellable/docs/18_BUILD_STATUS.md): Single source of truth for build milestones.

---

## ⚖️ License
Apache 2.0. Built for Razorpay AI Buildathon 2026.
