# 00. PROJECT BRIEF: SELLABLE

## 1. Project Overview
- **Project Name**: SELLABLE
- **Category / Track**: Razorpay AI Buildathon 2026 — Track 1: AI Growth & Agentic Commerce
- **Target Audience**: Digital Merchants, D2C Brands, AI Agent Platforms, Autonomous Buyers
- **Core Thesis**: As commerce transitions from human browsing to autonomous AI buyers and conversational commerce, merchants need an intelligent, policy-governed commercial decision layer to negotiate, bundle, price, and close transactions profitably without giving away margins or risking hallucinated commitments.

## 2. Core Problem
Autonomous AI buyers (and conversational shoppers) express nuanced intent with budgets, constraints, and urgency. Today's e-commerce infrastructure provides only static catalogs and rigid carts:
1. **Lost Conversion**: When an exact SKU is out of stock or slightly above budget, traditional carts return empty results or bounce the buyer.
2. **Margin Erosion / Uncontrolled Concessions**: Naive AI agents offer arbitrary discounts or hallucinate promises on delivery and inventory that cannot be fulfilled.
3. **No Financial Gating**: LLMs are often allowed to make money decisions directly, leading to catastrophic financial errors.
4. **Merchant Invisibility**: Merchants cannot see why AI buyers failed to purchase or how to configure their store to capture this emerging segment.

## 3. SELLABLE Solution
SELLABLE acts as the **Merchant-Controlled Commercial Decision Layer**:
- **Ingests Intent**: Parses unstructured, multi-variable buyer intent (budget, urgency, preferences).
- **Applies Merchant Policy**: Evaluates active merchant business objectives (e.g., profitable conversion, AOV, inventory clearance) alongside strict financial guardrails (minimum margin, max discount, protected products).
- **Proposes Adaptive Strategy**: Suggests commercial actions (`PROCEED`, `BUNDLE`, `SUBSTITUTE`, `RECONFIGURE`, `BOUNDED_CONCESSION`, `REJECT`).
- **Deterministic Gatekeeper**: Validates 100% of calculations, stock levels, margins, and policy rules in deterministic code. **Zero LLM authority over money.**
- **Razorpay Rails**: Creates orders, captures payments, and validates signatures via Razorpay Test Mode.
- **Continuous Optimization**: Benchmarks performance, flags merchant revenue leaks, and allows merchants to click `APPLY FIX` to mutate store rules and immediately see measured before/after revenue deltas.

## 4. Track 1 Alignment
| Track 1 Objective | SELLABLE Implementation |
| :--- | :--- |
| **Grow Merchant Revenue** | Adaptive bundling, intelligent substitutions, and bounded concessions capture lost buyer demand while enforcing minimum profit margins. |
| **Make Merchant Transactable by AI Buyers** | Structured intent APIs, agent-readable catalog representations, deterministic validation, and end-to-end Razorpay checkout. |
| **Every Money Action Explainable & Gated** | Strict separation: LLM proposes, deterministic Python gates enforce financial bounds. Complete audit trail for every transaction state. |
| **Hero Failure Handled Gracefully** | Price/inventory drift detection between recommendation and checkout triggers instant rejection and seamless replanning. |

## 5. Explicit Non-Goals
To maintain architectural purity and deliver a high-quality product, SELLABLE explicitly avoids:
- ❌ Being a generic customer support chatbot or AI companion.
- ❌ Building a multi-tenant marketplace platform.
- ❌ Allowing LLMs to write directly to payment gateways or mutate financial balances.
- ❌ Heavyweight local computer vision or VTON models that overload standard development machines.
- ❌ Premature distributed infrastructure (Kafka, Celery, Redis) where clean modular monolith services suffice.
