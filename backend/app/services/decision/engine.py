from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.decision import Decision, DecisionCheck
from app.db.models.buyer import BuyerIntent, ShoppingSession
from app.schemas.policy import MerchantPolicyBase
from app.schemas.decision import (
    DecisionProposal,
    ProposedItem,
    GateResult,
    DecisionResponse,
)
from app.services.catalog import CatalogService
from app.services.policy import PolicyService
from app.services.decision.gate import DeterministicFinancialGate
from app.services.audit import AuditService
from app.ai.providers import get_ai_provider
from app.core.logging import logger


class DecisionEngine:
    @staticmethod
    async def process_commercial_decision(
        db: AsyncSession,
        session_id: str,
        intent: BuyerIntent,
        merchant_id: str,
    ) -> Decision:
        # 1. Load active policy
        policy_model = await PolicyService.get_active_policy(db, merchant_id)
        if not policy_model:
            policy_schema = MerchantPolicyBase()
        else:
            policy_schema = MerchantPolicyBase.model_validate(policy_model)

        await AuditService.log_event(
            db=db,
            actor="SYSTEM",
            event_type="POLICY_LOADED",
            session_id=session_id,
            payload={"objective": policy_schema.objective, "min_margin": policy_schema.min_margin_percent},
        )

        # 2. Query candidate products
        candidates = []
        for cat in (intent.target_categories or ["Footwear"]):
            prods = await CatalogService.get_products_by_merchant(db, merchant_id, category=cat)
            for p in prods:
                for v in p.variants:
                    candidates.append({
                        "product_id": p.id,
                        "variant_id": v.id,
                        "sku": v.sku,
                        "title": f"{p.title} - {v.title}",
                        "category": p.category,
                        "price_inr": v.price_inr,
                        "cost_inr": v.cost_inr,
                        "available_units": v.inventory.available_units if v.inventory else 0,
                    })

        await AuditService.log_event(
            db=db,
            actor="AGENT",
            event_type="PRODUCTS_EVALUATED",
            session_id=session_id,
            payload={"candidate_count": len(candidates)},
        )

        # 3. Strategy Proposal via AI / Strategy logic
        ai = get_ai_provider()
        extraction_dict = {
            "target_categories": intent.target_categories,
            "max_budget_inr": intent.max_budget_inr,
            "hard_constraints": intent.hard_constraints or {},
            "soft_preferences": intent.soft_preferences or {},
            "urgency": intent.urgency,
        }
        
        # Build Proposal
        proposal = await DecisionEngine._generate_proposal(
            ai=ai,
            intent=intent,
            policy=policy_schema,
            candidates=candidates,
            session_id=session_id,
        )

        await AuditService.log_event(
            db=db,
            actor="AGENT",
            event_type="DECISION_PROPOSED",
            session_id=session_id,
            payload={
                "action": proposal.action,
                "items": [i.model_dump() for i in proposal.proposed_items],
                "discount_percent": proposal.suggested_discount_percent,
            },
        )

        # 4. Gate Evaluation (100% Deterministic)
        gate_result = await DeterministicFinancialGate.evaluate_proposal(
            db=db,
            proposal=proposal,
            merchant_policy=policy_schema,
            buyer_budget_inr=intent.max_budget_inr,
        )

        await AuditService.log_event(
            db=db,
            actor="GATE",
            event_type="POLICY_CHECKED",
            session_id=session_id,
            payload={
                "approved": gate_result.approved,
                "margin_percent": gate_result.margin_percent,
                "net_price_inr": gate_result.net_price_inr,
                "failed_checks": gate_result.failed_checks,
            },
        )

        # 5. Handle Rejection / Replanning if gate failed
        if not gate_result.approved and gate_result.replan_required:
            await AuditService.log_event(
                db=db,
                actor="GATE",
                event_type="DECISION_REJECTED",
                session_id=session_id,
                payload={"failed_checks": gate_result.failed_checks, "drift_detected": gate_result.drift_detected},
            )
            
            # Replan with in-stock substitutes
            replanned_proposal = await DecisionEngine._replan_compliant_basket(
                candidates=candidates,
                policy=policy_schema,
                budget=intent.max_budget_inr,
                session_id=session_id,
            )
            
            if replanned_proposal:
                await AuditService.log_event(
                    db=db,
                    actor="AGENT",
                    event_type="REPLAN_STARTED",
                    session_id=session_id,
                    payload={"action": replanned_proposal.action},
                )
                proposal = replanned_proposal
                gate_result = await DeterministicFinancialGate.evaluate_proposal(
                    db=db,
                    proposal=proposal,
                    merchant_policy=policy_schema,
                    buyer_budget_inr=intent.max_budget_inr,
                )

        # 6. Generate Plain-English Explanation
        explanation = await ai.explain_decision(
            action=gate_result.action,
            reason_codes=proposal.reason_codes,
            gate_summary=gate_result.model_dump(),
        )

        # 7. Persist Decision Record
        decision = Decision(
            session_id=session_id,
            action=gate_result.action,
            status="APPROVED" if gate_result.approved else "REJECTED",
            proposed_items=[i.model_dump() for i in proposal.proposed_items],
            gross_total_inr=gate_result.gross_total_inr,
            discount_inr=gate_result.discount_inr,
            net_price_inr=gate_result.net_price_inr,
            total_cost_inr=gate_result.total_cost_inr,
            margin_percent=gate_result.margin_percent,
            discount_percent=gate_result.discount_percent,
            reason_codes=proposal.reason_codes,
            explanation=explanation,
        )
        db.add(decision)
        await db.flush()

        # Persist Individual Checks
        for chk in gate_result.checks:
            db_chk = DecisionCheck(
                decision_id=decision.id,
                check_name=chk.check_name,
                passed=chk.passed,
                details=chk.details,
            )
            db.add(db_chk)

        await db.commit()
        await db.refresh(decision)
        return decision

    @staticmethod
    async def _generate_proposal(
        ai: Any,
        intent: BuyerIntent,
        policy: MerchantPolicyBase,
        candidates: List[Dict[str, Any]],
        session_id: str,
    ) -> DecisionProposal:
        if not candidates:
            return DecisionProposal(
                session_id=session_id,
                action="REJECT",
                proposed_items=[],
                reason_codes=["NO_CANDIDATES"],
                explanation="No products found in requested category.",
            )

        in_stock = [c for c in candidates if c.get("available_units", 0) > 0]
        
        # Check budget constraint
        budget = intent.max_budget_inr or 999999.0
        affordable = [c for c in in_stock if c["price_inr"] <= budget]

        if not affordable and in_stock:
            # Substitution or discount within bounds
            nearest = min(in_stock, key=lambda x: x["price_inr"])
            diff = nearest["price_inr"] - budget
            discount_needed = (diff / nearest["price_inr"]) * 100.0
            if discount_needed <= policy.max_discount_percent:
                return DecisionProposal(
                    session_id=session_id,
                    action="BOUNDED_CONCESSION",
                    proposed_items=[ProposedItem(
                        variant_id=nearest["variant_id"],
                        sku=nearest["sku"],
                        title=nearest["title"],
                        unit_price_inr=nearest["price_inr"],
                        unit_cost_inr=nearest["cost_inr"],
                        quantity=1,
                    )],
                    suggested_discount_percent=round(discount_needed, 1),
                    reason_codes=["BUDGET_ALIGNED_CONCESSION"],
                    explanation=f"Applied {round(discount_needed, 1)}% concession to match budget.",
                )

        if not in_stock and candidates:
            # Need out-of-stock substitution
            target = candidates[0]
            return DecisionProposal(
                session_id=session_id,
                action="SUBSTITUTE",
                proposed_items=[ProposedItem(
                    variant_id=target["variant_id"],
                    sku=target["sku"],
                    title=target["title"],
                    unit_price_inr=target["price_inr"],
                    unit_cost_inr=target["cost_inr"],
                    quantity=1,
                )],
                suggested_discount_percent=0.0,
                reason_codes=["OUT_OF_STOCK_SUBSTITUTION"],
                explanation="Substituted out-of-stock request with nearest variant.",
            )

        primary = affordable[0] if affordable else in_stock[0]

        # Bundling for AOV expansion if enabled
        if policy.prefer_bundles and len(affordable) > 1 and (affordable[0]["price_inr"] + affordable[1]["price_inr"] <= budget):
            secondary = affordable[1]
            return DecisionProposal(
                session_id=session_id,
                action="BUNDLE",
                proposed_items=[
                    ProposedItem(
                        variant_id=primary["variant_id"],
                        sku=primary["sku"],
                        title=primary["title"],
                        unit_price_inr=primary["price_inr"],
                        unit_cost_inr=primary["cost_inr"],
                        quantity=1,
                    ),
                    ProposedItem(
                        variant_id=secondary["variant_id"],
                        sku=secondary["sku"],
                        title=secondary["title"],
                        unit_price_inr=secondary["price_inr"],
                        unit_cost_inr=secondary["cost_inr"],
                        quantity=1,
                    ),
                ],
                suggested_discount_percent=min(policy.max_discount_percent, 5.0),
                reason_codes=["AOV_EXPANSION_BUNDLE"],
                explanation=f"Bundled {primary['title']} with {secondary['title']} for added value.",
            )

        return DecisionProposal(
            session_id=session_id,
            action="PROCEED",
            proposed_items=[ProposedItem(
                variant_id=primary["variant_id"],
                sku=primary["sku"],
                title=primary["title"],
                unit_price_inr=primary["price_inr"],
                unit_cost_inr=primary["cost_inr"],
                quantity=1,
            )],
            suggested_discount_percent=0.0,
            reason_codes=["DIRECT_CATALOG_MATCH"],
            explanation=f"Direct match found: {primary['title']}.",
        )

    @staticmethod
    async def _replan_compliant_basket(
        candidates: List[Dict[str, Any]],
        policy: MerchantPolicyBase,
        budget: float | None,
        session_id: str,
    ) -> Optional[DecisionProposal]:
        # Filter for verified in-stock items with acceptable margins
        in_stock_compliant = []
        for c in candidates:
            if c.get("available_units", 0) > 0:
                item_margin = ((c["price_inr"] - c["cost_inr"]) / c["price_inr"]) * 100.0
                if item_margin >= policy.min_margin_percent:
                    if budget is None or c["price_inr"] <= budget:
                        in_stock_compliant.append(c)

        if not in_stock_compliant:
            return None

        selected = in_stock_compliant[0]
        return DecisionProposal(
            session_id=session_id,
            action="SUBSTITUTE",
            proposed_items=[ProposedItem(
                variant_id=selected["variant_id"],
                sku=selected["sku"],
                title=selected["title"],
                unit_price_inr=selected["price_inr"],
                unit_cost_inr=selected["cost_inr"],
                quantity=1,
            )],
            suggested_discount_percent=0.0,
            reason_codes=["REPLANNED_IN_STOCK_MATCH"],
            explanation=f"Replanned with verified in-stock substitute: {selected['title']}.",
        )
