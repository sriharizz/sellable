# 05. AI ARCHITECTURE & PROMPT MANAGEMENT: SELLABLE

## 1. Core Architectural Principle
> **LLM Proposes. Deterministic Code Disposes. Razorpay Executes.**

Under no circumstances is an LLM trusted with financial execution, direct database mutations, or unvalidated payment creation. All model outputs flow through strict Pydantic v2 schemas and deterministic Python validation gates.

---

## 2. LLM Provider Abstraction
SELLABLE abstracts all LLM calls behind a unified interface:

```python
class BaseAIProvider(ABC):
    @abstractmethod
    async def extract_buyer_intent(self, user_query: str, session_context: dict) -> BuyerIntentExtraction:
        ...

    @abstractmethod
    async def compile_merchant_policy(self, natural_language_policy: str) -> MerchantPolicyCompilation:
        ...

    @abstractmethod
    async def propose_commercial_strategy(
        self,
        buyer_intent: BuyerIntentExtraction,
        merchant_policy: MerchantPolicySchema,
        candidate_products: list[dict]
    ) -> StrategyProposal:
        ...

    @abstractmethod
    async def explain_decision(self, decision_context: dict) -> str:
        ...
```

### Supported Providers
1. **MockProvider**: Zero-latency, deterministic local provider designed for tests, demo mode, and offline benchmarking without API keys.
2. **GeminiProvider**: Uses Google Gemini models (e.g. `gemini-2.5-flash`) for production intent extraction and structured policy generation.
3. **OpenAIProvider**: OpenAI GPT-4o / GPT-4o-mini with native JSON mode / structured outputs.
4. **GroqProvider**: Ultra-low latency Llama-3 inference for sub-second agentic commerce responses.

---

## 3. Structured Prompts & Schemas

Major prompts are strictly decoupled from Python business logic and stored in `backend/app/ai/prompts/`:

### 3.1 `intent_extraction.v1.txt`
Extracts structured query parameters:
- `target_categories`: list of identified catalog categories.
- `max_budget_inr`: numeric budget cap if stated or implied.
- `hard_constraints`: attributes required by the buyer (e.g. color, size, max delivery days).
- `soft_preferences`: negotiable preferences.
- `urgency`: urgency level (`LOW`, `MEDIUM`, `HIGH`).

### 3.2 `policy_compiler.v1.txt`
Compiles merchant free-text guidelines into structured guardrails:
- `objective`: target commerce goal.
- `min_margin_percent`: numerical margin threshold.
- `max_discount_percent`: numerical ceiling on discounts.
- `protected_products`: list of SKUs exempted from discounts.

### 3.3 `strategy_proposal.v1.txt`
Suggests candidate basket configurations:
- `action`: `PROCEED` | `BUNDLE` | `SUBSTITUTE` | `RECONFIGURE` | `BOUNDED_CONCESSION` | `REJECT`.
- `selected_items`: list of item SKUs and quantities.
- `suggested_discount_percent`: requested discount (if any).
- `rationale`: commercial justification for the proposed structure.

---

## 4. Error Handling & Validation Fallbacks
1. **Schema Validation Failure**: If LLM output fails Pydantic schema validation, the system automatically retries once with temperature 0.0 and explicit schema error feedback.
2. **Fallback Strategy**: If the retry fails or the provider is unreachable, SELLABLE falls back to deterministic rule-based catalog matching (exact category + in-stock filter + zero discount), ensuring commerce is never halted by an LLM outage.
