# 15. GITHUB RUNBOOK & REPRODUCIBILITY GUIDE: SELLABLE

Follow these exact steps to clone, configure, seed, execute, test, and benchmark the complete SELLABLE repository from scratch.

---

## 1. Prerequisites
- **Git**
- **Python 3.11+**
- **Node.js 18+ and npm**
- *(Optional)* Razorpay Test Mode API keys (mock mode works out-of-the-box without keys).

---

## 2. Step-by-Step Installation

### Step 1: Clone Repository
```bash
git clone https://github.com/your-org/sellable.git
cd sellable
```

### Step 2: Configure Environment
```bash
cp .env.example .env
```
*(Default `.env` is preconfigured for local zero-dependency development using SQLite and Mock LLM).*

### Step 3: Setup Backend Virtual Environment
```bash
cd backend
python -m venv .venv

# On Windows PowerShell:
.venv\Scripts\Activate.ps1

# On macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
cd ..
```

### Step 4: Setup Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

---

## 3. Database Initialization & Seeding
```bash
python scripts/seed_database.py
```
*Creates SQLite database at `data/sellable.db` populated with sample merchants, catalog items, variants, inventories, and policy configurations.*

---

## 4. Running the Application

### Terminal 1: Backend Server (FastAPI)
```bash
cd backend
# With virtualenv activated:
uvicorn app.main:app --reload --port 8000
```
- API Docs: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/api/v1/health`

### Terminal 2: Frontend Client (Vite + React)
```bash
cd frontend
npm run dev
```
- Buyer View: `http://localhost:5173/buyer`
- Merchant Control Center: `http://localhost:5173/merchant`

---

## 5. Automated Testing & Benchmark Runs

### Run All Backend Tests (Units, Gates, Hero Failure Drift)
```bash
python scripts/run_all_tests.py
```

### Run Standalone Benchmark
```bash
python benchmark/run.py --mode compare
```

### Reset Demo Environment
```bash
python scripts/reset_demo.py
```
