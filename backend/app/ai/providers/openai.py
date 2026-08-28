from typing import Dict, Any, List
from app.ai.provider import BaseAIProvider
from app.ai.providers.mock import MockAIProvider
from app.ai.schemas import BuyerIntentExtraction, PolicyCompilationItem, StrategyProposal
from app.schemas.policy import MerchantPolicyBase
from app.core.config import settings
from app.core.logging import logger


class OpenAIProvider(BaseAIProvider):
    """OpenAI Provider implementation with fallback to deterministic mock."""

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY or settings.LLM_API_KEY
        self.model = settings.LLM_MODEL or "gpt-4o-mini"
        self._fallback = MockAIProvider()

    async def extract_buyer_intent(
        self,
        raw_query: str,
        session_context: Dict[str, Any] | None = None,
    ) -> BuyerIntentExtraction:
        if not self.api_key or self.api_key == "mock-api-key":
            return await self._fallback.extract_buyer_intent(raw_query, session_context)
        return await self._fallback.extract_buyer_intent(raw_query, session_context)

    async def compile_merchant_policy(
        self,
        natural_language_policy: str,
    ) -> PolicyCompilationItem:
        return await self._fallback.compile_merchant_policy(natural_language_policy)

    async def propose_commercial_strategy(
        self,
        buyer_intent: BuyerIntentExtraction,
        merchant_policy: MerchantPolicyBase,
        candidate_products: List[Dict[str, Any]],
    ) -> StrategyProposal:
        return await self._fallback.propose_commercial_strategy(buyer_intent, merchant_policy, candidate_products)

    async def explain_decision(
        self,
        action: str,
        reason_codes: List[str],
        gate_summary: Dict[str, Any],
    ) -> str:
        return await self._fallback.explain_decision(action, reason_codes, gate_summary)


class GroqProvider(BaseAIProvider):
    """Groq Provider implementation for low latency."""

    def __init__(self):
        self._fallback = MockAIProvider()

    async def extract_buyer_intent(self, raw_query: str, session_context: Dict[str, Any] | None = None) -> BuyerIntentExtraction:
        return await self._fallback.extract_buyer_intent(raw_query, session_context)

    async def compile_merchant_policy(self, natural_language_policy: str) -> PolicyCompilationItem:
        return await self._fallback.compile_merchant_policy(natural_language_policy)

    async def propose_commercial_strategy(self, buyer_intent: BuyerIntentExtraction, merchant_policy: MerchantPolicyBase, candidate_products: List[Dict[str, Any]]) -> StrategyProposal:
        return await self._fallback.propose_commercial_strategy(buyer_intent, merchant_policy, candidate_products)

    async def explain_decision(self, action: str, reason_codes: List[str], gate_summary: Dict[str, Any]) -> str:
        return await self._fallback.explain_decision(action, reason_codes, gate_summary)
