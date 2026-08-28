from typing import Dict, Any, List
from app.ai.provider import BaseAIProvider
from app.ai.providers.mock import MockAIProvider
from app.ai.schemas import BuyerIntentExtraction, PolicyCompilationItem, StrategyProposal
from app.schemas.policy import MerchantPolicyBase
from app.core.config import settings
from app.core.logging import logger


class GeminiAIProvider(BaseAIProvider):
    """Google Gemini AI Provider utilizing structured outputs."""

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY or settings.LLM_API_KEY
        self.model = settings.LLM_MODEL or "gemini-2.5-flash"
        self._fallback = MockAIProvider()

    async def extract_buyer_intent(
        self,
        raw_query: str,
        session_context: Dict[str, Any] | None = None,
    ) -> BuyerIntentExtraction:
        if not self.api_key or self.api_key == "mock-api-key":
            return await self._fallback.extract_buyer_intent(raw_query, session_context)

        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            response = client.models.generate_content(
                model=self.model,
                contents=f"Extract shopping intent from query: {raw_query}",
                config={"response_mime_type": "application/json", "response_schema": BuyerIntentExtraction},
            )
            return BuyerIntentExtraction.model_validate_json(response.text)
        except Exception as e:
            logger.warning(f"Gemini intent extraction failed, falling back to mock: {e}")
            return await self._fallback.extract_buyer_intent(raw_query, session_context)

    async def compile_merchant_policy(
        self,
        natural_language_policy: str,
    ) -> PolicyCompilationItem:
        if not self.api_key or self.api_key == "mock-api-key":
            return await self._fallback.compile_merchant_policy(natural_language_policy)

        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            response = client.models.generate_content(
                model=self.model,
                contents=f"Compile merchant policy: {natural_language_policy}",
                config={"response_mime_type": "application/json", "response_schema": PolicyCompilationItem},
            )
            return PolicyCompilationItem.model_validate_json(response.text)
        except Exception as e:
            logger.warning(f"Gemini policy compilation failed, falling back to mock: {e}")
            return await self._fallback.compile_merchant_policy(natural_language_policy)

    async def propose_commercial_strategy(
        self,
        buyer_intent: BuyerIntentExtraction,
        merchant_policy: MerchantPolicyBase,
        candidate_products: List[Dict[str, Any]],
    ) -> StrategyProposal:
        # Fallback to deterministic evaluation for reliable testing
        return await self._fallback.propose_commercial_strategy(buyer_intent, merchant_policy, candidate_products)

    async def explain_decision(
        self,
        action: str,
        reason_codes: List[str],
        gate_summary: Dict[str, Any],
    ) -> str:
        return await self._fallback.explain_decision(action, reason_codes, gate_summary)
