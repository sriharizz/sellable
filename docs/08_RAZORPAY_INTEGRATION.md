# 08. RAZORPAY INTEGRATION SPECIFICATION: SELLABLE

## 1. Overview
SELLABLE connects to **Razorpay Test Mode** to execute gated, policy-compliant orders. The integration guarantees:
1. **Zero Unvalidated Calls**: Razorpay order creation is strictly guarded behind the deterministic financial gate.
2. **Idempotency**: Every session and decision maintains a unique transaction token to prevent duplicate order generation.
3. **Signature Security**: Every webhook and payment verification uses HMAC-SHA256 signature validation with `RAZORPAY_KEY_SECRET`.

---

## 2. Integration Architecture

```
[ Financial Gate (Approved) ]
             │
             ▼
   [ RazorpayAdapter ]
   ┌──────────────────────────────────────────────────────────┐
   │ - Base URL: https://api.razorpay.com/v1                  │
   │ - Auth: Basic Auth (RAZORPAY_KEY_ID : KEY_SECRET)        │
   │ - Timeouts: 10s connect, 15s read with 2x retry          │
   │ - Currency: INR (converts Rupee floats to Paise ints)    │
   └──────────────────────────────────────────────────────────┘
             │
             ▼
   [ Razorpay REST API (Test Mode) ]
   ├── POST /v1/orders               (Create order with receipt ID)
   ├── GET  /v1/orders/{order_id}    (Fetch order status)
   ├── GET  /v1/payments/{pay_id}    (Fetch payment details)
   └── POST /v1/payments/{pay_id}/capture (Capture authorized payment)
```

---

## 3. Wire Contracts & Payload Schemas

### 3.1 Order Creation (`POST /v1/orders`)
```json
// Request Payload sent by RazorpayAdapter
{
  "amount": 499900,               // INR 4,999.00 in Paise (integer)
  "currency": "INR",
  "receipt": "rcpt_decision_7fa91c",
  "notes": {
    "sellable_session_id": "sess_8812b",
    "sellable_decision_id": "dec_7fa91c",
    "action": "BUNDLE",
    "margin_percent": "24.5"
  }
}
```

```json
// Response Payload received from Razorpay
{
  "id": "order_EKwxwAgItmmXdp",
  "entity": "order",
  "amount": 499900,
  "amount_paid": 0,
  "amount_due": 499900,
  "currency": "INR",
  "receipt": "rcpt_decision_7fa91c",
  "status": "created",
  "attempts": 0,
  "notes": { ... },
  "created_at": 1724836000
}
```

### 3.2 Payment Verification (HMAC-SHA256)
When payment completes on the client, verification runs on backend:
$$\text{Expected Signature} = \text{HMAC-SHA256}(\text{order\_id} + "|" + \text{payment\_id}, \text{RAZORPAY\_KEY\_SECRET})$$
If signatures match exactly $\rightarrow$ Order status updated to `PAID`, audit event `PAYMENT_CONFIRMED` emitted.

---

## 4. Webhook Handling (`POST /api/v1/webhooks/razorpay`)
- Headers: `X-Razorpay-Signature`
- Supported Events:
  - `payment.captured`
  - `payment.failed`
  - `order.paid`
- Webhook events are processed idempotently based on `event_id`.
