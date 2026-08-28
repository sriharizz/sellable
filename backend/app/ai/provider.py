from abc import ABC, abstractmethod
from typing import Dict, Any, List
from app.ai.schemas import BuyerIntentExtraction, PolicyCompilationItem, StrategyProposal
from app.schemas.policy import MerchantPolicyBase


class BaseAIProvider(ABC):
    """Abstract interface for AI model providers."""

    @abstractmethod
    async def extract_buyer_intent(
        self,
        raw_query: str,
        session_context: Dict[str, Any] | None = None,
    ) -> BuyerIntentExtraction:
        """Extracts structured intent from buyer natural language query."""
        pass

    @abstractmethod
    async def compile_merchant_policy(
        self,
        natural_language_policy: str,
    ) -> PolicyCompilationItem:
        """Compiles merchant natural language rules into structured policy."""
        pass

    @abstractmethod
    async def propose_commercial_strategy(
        self,
        buyer_intent: BuyerIntentExtraction,
        merchant_policy: MerchantPolicyBase,
        candidate_products: List[Dict[str, Any]],
    ) -> StrategyProposal:
        """Proposes a candidate commercial strategy (BUNDLE, SUBSTITUTE, etc.)."""
        pass

    @abstractmethod
    async def explain_decision(
        self,
        action: str,
        reason_codes: List[str],
        gate_summary: Dict[str, Any],
    ) -> str:
        """Generates buyer/merchant-friendly plain English explanation."""
        pass
