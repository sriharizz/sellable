# 04. DATA MODEL & SCHEMA SPECIFICATION: SELLABLE

## 1. Entity-Relationship Model Overview

```mermaid
erDiagram
    Merchant ||--o{ MerchantPolicy : configures
    Merchant ||--o{ Product : owns
    Product ||--o{ ProductVariant : contains
    ProductVariant ||--o{ Inventory : tracks
    Product ||--o{ DeliveryRule : defines
    
    Buyer ||--o{ ShoppingSession : initiates
    ShoppingSession ||--o{ BuyerIntent : submits
    ShoppingSession ||--o{ Decision : generates
    Decision ||--o{ DecisionCheck : records
    Decision ||--o{ Intervention : contains
    
    ShoppingSession ||--o{ Basket : builds
    Basket ||--o{ BasketItem : holds
    Basket ||--o{ Order : converts_to
    Order ||--o{ Payment : receives
    Payment ||--o{ WebhookEvent : logs
    
    ShoppingSession ||--o{ AuditEvent : emits
    
    BenchmarkScenario ||--o{ BenchmarkRun : executes
    BenchmarkRun ||--o{ BenchmarkResult : outputs
    BenchmarkResult ||--o{ MerchantRecommendation : generates
    MerchantRecommendation ||--o{ MerchantChange : applies
    MerchantChange ||--o{ BenchmarkComparison : measures
```

---

## 2. Core Entities & Field Specifications

### 2.1 Merchant & Policy
- **Merchant**:
  - `id`: String (UUID)
  - `name`: String
  - `currency`: String (Default: `"INR"`)
  - `created_at`: DateTime
- **MerchantPolicy**:
  - `id`: String (UUID)
  - `merchant_id`: String (FK $\rightarrow$ Merchant)
  - `objective`: Enum (`PROFITABLE_CONVERSION`, `AOV_MAXIMIZATION`, `MARGIN_PROTECTION`, `INVENTORY_CLEARANCE`)
  - `min_margin_percent`: Float (e.g. `20.0`)
  - `max_discount_percent`: Float (e.g. `15.0`)
  - `never_exceed_buyer_budget`: Boolean (Default: `True`)
  - `prefer_in_stock`: Boolean (Default: `True`)
  - `prefer_bundles`: Boolean (Default: `True`)
  - `protected_products`: List[String] (SKU IDs exempted from discounts)
  - `bundle_rules`: JSON (Pre-approved pairing discounts)
  - `is_active`: Boolean
  - `updated_at`: DateTime

### 2.2 Catalog & Inventory
- **Product**:
  - `id`: String (UUID / SKU)
  - `merchant_id`: String (FK)
  - `title`: String
  - `description`: String
  - `category`: String
  - `tags`: List[String]
  - `base_price_inr`: Float
  - `cost_inr`: Float (Base cost to compute margin)
  - `is_active`: Boolean
- **ProductVariant**:
  - `id`: String (UUID)
  - `product_id`: String (FK)
  - `sku`: String
  - `attributes`: JSON (e.g. `{"size": "L", "color": "Navy"}`)
  - `price_inr`: Float
  - `cost_inr`: Float
- **Inventory**:
  - `id`: String (UUID)
  - `variant_id`: String (FK)
  - `available_units`: Integer
  - `reserved_units`: Integer
  - `updated_at`: DateTime
- **DeliveryRule**:
  - `id`: String (UUID)
  - `product_id`: String (FK)
  - `pincode_zone`: String
  - `estimated_days`: Integer
  - `shipping_cost_inr`: Float

### 2.3 Buyer & Shopping Session
- **Buyer**:
  - `id`: String (UUID / Identifier)
  - `name`: Optional[String]
  - `is_ai_agent`: Boolean
  - `created_at`: DateTime
- **ShoppingSession**:
  - `id`: String (UUID)
  - `buyer_id`: String (FK)
  - `merchant_id`: String (FK)
  - `status`: Enum (`ACTIVE`, `CHECKOUT_INITIATED`, `COMPLETED`, `ABANDONED`)
  - `created_at`: DateTime
- **BuyerIntent**:
  - `id`: String (UUID)
  - `session_id`: String (FK)
  - `raw_query`: String
  - `target_categories`: List[String]
  - `max_budget_inr`: Optional[Float]
  - `hard_constraints`: JSON (e.g. `{"size": "M", "delivery_days_max": 3}`)
  - `soft_preferences`: JSON (e.g. `{"color": "Dark", "eco_friendly": true}`)
  - `urgency`: Enum (`LOW`, `MEDIUM`, `HIGH`)

### 2.4 Decision & Financial Gate
- **Decision**:
  - `id`: String (UUID)
  - `session_id`: String (FK)
  - `action`: Enum (`PROCEED`, `BUNDLE`, `SUBSTITUTE`, `RECONFIGURE`, `BOUNDED_CONCESSION`, `REJECT`)
  - `status`: Enum (`PROPOSED`, `VALIDATING`, `APPROVED`, `REJECTED`, `EXECUTED`)
  - `proposed_items`: JSON
  - `total_price_inr`: Float
  - `total_cost_inr`: Float
  - `margin_percent`: Float
  - `discount_percent`: Float
  - `reason_codes`: List[String]
  - `explanation`: String
  - `created_at`: DateTime
- **DecisionCheck**:
  - `id`: String (UUID)
  - `decision_id`: String (FK)
  - `check_name`: String (`BUDGET`, `INVENTORY`, `MARGIN`, `DISCOUNT`, `POLICY`)
  - `passed`: Boolean
  - `details`: JSON

### 2.5 Orders & Payments (Razorpay)
- **Order**:
  - `id`: String (UUID)
  - `session_id`: String (FK)
  - `decision_id`: String (FK)
  - `razorpay_order_id`: String (e.g. `"order_M12345678"`)
  - `amount_paise`: Integer (INR in Paise)
  - `currency`: String (`"INR"`)
  - `status`: Enum (`CREATED`, `ATTEMPTED`, `PAID`, `FAILED`)
  - `created_at`: DateTime
- **Payment**:
  - `id`: String (UUID)
  - `order_id`: String (FK)
  - `razorpay_payment_id`: String
  - `razorpay_signature`: String
  - `amount_paise`: Integer
  - `status`: Enum (`AUTHORIZED`, `CAPTURED`, `FAILED`)
  - `verified`: Boolean
  - `created_at`: DateTime

### 2.6 Audit Trail & Benchmark
- **AuditEvent**:
  - `id`: String (UUID)
  - `session_id`: Optional[String]
  - `actor`: Enum (`BUYER`, `MERCHANT`, `AGENT`, `GATE`, `RAZORPAY`, `SYSTEM`)
  - `event_type`: String
  - `entity_id`: Optional[String]
  - `payload`: JSON
  - `created_at`: DateTime
- **BenchmarkScenario / Run / Result**:
  - Records simulation runs, baseline vs SELLABLE comparisons, and merchant before/after improvements.
