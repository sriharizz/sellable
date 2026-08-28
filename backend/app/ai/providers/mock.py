import re
from typing import Dict, Any, List
from app.ai.provider import BaseAIProvider
from app.ai.schemas import BuyerIntentExtraction, PolicyCompilationItem, StrategyProposal, StrategyProposedItem
from app.schemas.policy import MerchantPolicyBase


class MockAIProvider(BaseAIProvider):
    """Deterministic, zero-latency mock AI provider for tests and local demo mode."""

    async def extract_buyer_intent(
        self,
        raw_query: str,
        session_context: Dict[str, Any] | None = None,
    ) -> BuyerIntentExtraction:
        lower_q = raw_query.lower()
        
        # Simple regex heuristics for mock mode
        budget = None
        budget_match = re.search(r'(?:under|below|budget|max|rs\.?|inr)\s*[:=]?\s*(\d+[\d,]*)', lower_q)
        if budget_match:
            try:
                budget = float(budget_match.group(1).replace(",", ""))
            except ValueError:
                budget = None

        categories = []
        if "shoe" in lower_q or "runner" in lower_q or "sneaker" in lower_q:
            categories.append("Footwear")
        if "sock" in lower_q:
            categories.append("Accessories")
        if "jacket" in lower_q or "shirt" in lower_q or "apparel" in lower_q:
            categories.append("Apparel")
        if not categories:
            categories.append("General")

        constraints = {}
        size_match = re.search(r'size\s*[:=]?\s*(\d+|xs|s|m|l|xl)', lower_q)
        if size_match:
            constraints["size"] = size_match.group(1).upper()

        return BuyerIntentExtraction(
            target_categories=categories,
            max_budget_inr=budget,
            hard_constraints=constraints,
            soft_preferences={"query_keywords": lower_q.split()[:5]},
            urgency="HIGH" if ("urgent" in lower_q or "asap" in lower_q or "today" in lower_q) else "MEDIUM",
        )

    async def compile_merchant_policy(
        self,
        natural_language_policy: str,
    ) -> PolicyCompilationItem:
        lower_p = natural_language_policy.lower()
        objective = "PROFITABLE_CONVERSION"
        if "aov" in lower_p or "bundle" in lower_p or "order value" in lower_p:
            objective = "AOV_MAXIMIZATION"
        elif "margin" in lower_p or "protect" in lower_p:
            objective = "MARGIN_PROTECTION"
        elif "clear" in lower_p or "inventory" in lower_p or "stock" in lower_p:
            objective = "INVENTORY_CLEARANCE"

        min_margin = 20.0
        margin_match = re.search(r'(\d+)%\s*margin', lower_p)
        if margin_match:
            min_margin = float(margin_match.group(1))

        max_discount = 10.0
        discount_match = re.search(r'(\d+)%\s*discount', lower_p)
        if discount_match:
            max_discount = float(discount_match.group(1))

        return PolicyCompilationItem(
            objective=objective,
            min_margin_percent=min_margin,
            max_discount_percent=max_discount,
            never_exceed_buyer_budget=True,
            prefer_in_stock=True,
            prefer_bundles=True,
            protected_products=[],
        )

    async def propose_commercial_strategy(
        self,
        buyer_intent: BuyerIntentExtraction,
        merchant_policy: MerchantPolicyBase,
        candidate_products: List[Dict[str, Any]],
    ) -> StrategyProposal:
        if not candidate_products:
            return StrategyProposal(
                action="REJECT",
                selected_items=[],
                suggested_discount_percent=0.0,
                reason_codes=["NO_MATCHING_PRODUCTS"],
                rationale="No candidate products match the requested criteria in the active catalog.",
            )

        # Sort candidate products by price
        available = [p for p in candidate_products if p.get("available_units", 0) > 0]
        if not available:
            # Substitution proposal
            sub = candidate_products[0]
            return StrategyProposal(
                action="SUBSTITUTE",
                selected_items=[StrategyProposedItem(sku=sub.get("sku", "SKU-DEFAULT"), quantity=1)],
                suggested_discount_percent=0.0,
                reason_codes=["PRIMARY_OOS_SUBSTITUTION"],
                rationale=f"Primary item was out of stock. Selected nearest match {sub.get('title')}.",
            )

        primary = available[0]

        # Check bundling
        if merchant_policy.prefer_bundles and len(available) > 1:
            secondary = available[1]
            return StrategyProposal(
                action="BUNDLE",
                selected_items=[
                    StrategyProposedItem(sku=primary.get("sku", "SKU-1"), quantity=1),
                    StrategyProposedItem(sku=secondary.get("sku", "SKU-2"), quantity=1),
                ],
                suggested_discount_percent=min(merchant_policy.max_discount_percent, 5.0),
                reason_codes=["AOV_EXPANSION_BUNDLE"],
                rationale=f"Proposed complementary bundle: {primary.get('title')} + {secondary.get('title')}.",
            )

        return StrategyProposal(
            action="PROCEED",
            selected_items=[StrategyProposedItem(sku=primary.get("sku", "SKU-1"), quantity=1)],
            suggested_discount_percent=0.0,
            reason_codes=["EXACT_CATALOG_MATCH"],
            rationale=f"Selected exact match {primary.get('title')}.",
        )

    async def explain_decision(
        self,
        action: str,
        reason_codes: List[str],
        gate_summary: Dict[str, Any],
    ) -> str:
        if action == "BUNDLE":
            return f"We bundled complementary items with an approved {gate_summary.get('discount_percent', 0)}% discount to maximize value while preserving your stated budget."
        elif action == "SUBSTITUTE":
            return "The requested item was unavailable in real-time inventory. We found a fully compatible, in-stock alternative that satisfies all your requirements."
        elif action == "REJECT":
            return "We could not find an option that meets your requirements without violating safety or pricing bounds."
        return "Your requested order was verified and approved by the commercial safety gate."
