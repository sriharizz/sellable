# 17. TESTING STRATEGY & SUITE SPECIFICATION: SELLABLE

## 1. Testing Philosophy
Testing in SELLABLE mirrors our central architectural principle:
- **Unit & Policy Tests**: Exhaustively test deterministic margin calculations, budget checks, and discount bounds without requiring external network calls.
- **Gate Tests**: Verify that invalid proposals, negative margins, and out-of-stock items are 100% blocked before reaching transaction layers.
- **Hero Failure Tests**: Reproduce race conditions (price and stock drift) to prove graceful recovery and replanning.
- **Razorpay Adapter Tests**: Verify payload structures, signature verifiers, and error handling against mock and test fixtures.

---

## 2. Test Directory Structure

```
backend/tests/
├── unit/
│   ├── test_margin_math.py         # Exact margin and discount arithmetic
│   ├── test_intent_schema.py       # Pydantic validation of buyer queries
│   └── test_audit_service.py       # Audit logging and JSON persistence
├── policy/
│   ├── test_margin_gate.py         # Margin floor enforcement
│   ├── test_budget_gate.py         # Buyer budget ceiling enforcement
│   ├── test_discount_gate.py       # Maximum discount constraints
│   └── test_protected_skus.py      # Immunity of protected products
├── decision/
│   ├── test_bundling_strategy.py   # Bundling logic and complement matching
│   └── test_substitutions.py       # Out-of-stock substitution generation
├── razorpay/
│   ├── test_adapter_contracts.py   # Order payload generation & error handling
│   └── test_signature_verify.py    # HMAC-SHA256 signature verification
└── failure_scenarios/
    └── test_inventory_price_drift.py # Hero failure: drift detection & replan
```

---

## 3. Running Test Suites

### Execute Full Backend Test Suite
```bash
pytest backend/tests/ -v --tb=short
```

### Run Policy & Gate Tests Only
```bash
pytest backend/tests/policy/ -v
```

### Run Hero Failure Drift Test
```bash
pytest backend/tests/failure_scenarios/test_inventory_price_drift.py -v
```

### Benchmark Consistency Validation
```bash
python benchmark/run.py --verify-reproducibility
```
