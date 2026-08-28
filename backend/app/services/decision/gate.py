from typing import List, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.catalog import ProductVariant, Inventory
from app.schemas.policy import MerchantPolicyBase
from app.schemas.decision import DecisionProposal, ProposedItem, GateResult, DecisionCheckSchema
from app.services.catalog import CatalogService
from app.core.logging import logger


class DeterministicFinancialGate:
    """
    100% Deterministic Python Safety Gate.
    The LLM MUST NEVER be trusted with money.
    All calculations, margin constraints, and stock checks are executed here.
    """

    @staticmethod
    async def evaluate_proposal(
        db: AsyncSession,
        proposal: DecisionProposal,
        merchant_policy: MerchantPolicyBase,
        buyer_budget_inr: float | None = None,
    ) -> GateResult:
        checks: List[DecisionCheckSchema] = []
        failed_checks: List[str] = []
        drift_detected = False

        if proposal.action == "REJECT" or not proposal.proposed_items:
            return GateResult(
                approved=False,
                action="REJECT",
                gross_total_inr=0.0,
                discount_inr=0.0,
                net_price_inr=0.0,
                total_cost_inr=0.0,
                margin_percent=0.0,
                discount_percent=0.0,
                failed_checks=["PROPOSAL_REJECTED_OR_EMPTY"],
                checks=[
                    DecisionCheckSchema(
                        check_name="PROPOSAL_VALIDITY",
                        passed=False,
                        details={"reason": "Proposal was rejected by strategy engine or contained 0 items."},
                    )
                ],
                drift_detected=False,
                replan_required=False,
            )

        # 1. LIVE INVENTORY & DRIFT CHECK
        gross_total = 0.0
        total_cost = 0.0
        stock_passed = True
        inventory_details = []

        for item in proposal.proposed_items:
            variant = await CatalogService.get_variant_by_sku(db, item.sku)
            if not variant:
                stock_passed = False
                failed_checks.append(f"SKU_NOT_FOUND_{item.sku}")
                inventory_details.append({"sku": item.sku, "status": "NOT_FOUND"})
                drift_detected = True
                continue

            # Real-time inventory check
            in_stock = await CatalogService.check_inventory(db, variant.id, item.quantity)
            if not in_stock:
                stock_passed = False
                failed_checks.append(f"OUT_OF_STOCK_{item.sku}")
                inventory_details.append({
                    "sku": item.sku,
                    "status": "OUT_OF_STOCK",
                    "available": variant.inventory.available_units if variant.inventory else 0,
                    "requested": item.quantity,
                })
                drift_detected = True
            else:
                inventory_details.append({"sku": item.sku, "status": "IN_STOCK"})

            # Price Drift Check (Live DB price vs proposed price)
            if abs(variant.price_inr - item.unit_price_inr) > 0.01:
                logger.warning(f"Price drift detected on {item.sku}: proposed={item.unit_price_inr} live={variant.price_inr}")
                drift_detected = True

            # Use live verified numbers
            gross_total += variant.price_inr * item.quantity
            total_cost += variant.cost_inr * item.quantity

        checks.append(DecisionCheckSchema(
            check_name="INVENTORY_CHECK",
            passed=stock_passed,
            details={"items": inventory_details},
        ))

        # 2. DISCOUNT CEILING CHECK
        requested_discount = max(0.0, proposal.suggested_discount_percent)
        discount_passed = requested_discount <= merchant_policy.max_discount_percent
        if not discount_passed:
            failed_checks.append("DISCOUNT_EXCEEDED_MAX_LIMIT")

        checks.append(DecisionCheckSchema(
            check_name="DISCOUNT_CHECK",
            passed=discount_passed,
            details={
                "requested_discount_percent": requested_discount,
                "max_allowed_percent": merchant_policy.max_discount_percent,
            },
        ))

        # Apply Discount
        discount_amount = gross_total * (requested_discount / 100.0)
        net_price = gross_total - discount_amount

        # 3. MARGIN CALCULATION CHECK
        if net_price > 0:
            realized_margin = ((net_price - total_cost) / net_price) * 100.0
        else:
            realized_margin = 0.0

        margin_passed = realized_margin >= merchant_policy.min_margin_percent
        if not margin_passed:
            failed_checks.append("MARGIN_BELOW_MINIMUM_THRESHOLD")

        checks.append(DecisionCheckSchema(
            check_name="MARGIN_CHECK",
            passed=margin_passed,
            details={
                "net_price_inr": net_price,
                "total_cost_inr": total_cost,
                "realized_margin_percent": round(realized_margin, 2),
                "required_min_margin_percent": merchant_policy.min_margin_percent,
            },
        ))

        # 4. BUYER BUDGET CHECK
        budget_passed = True
        if merchant_policy.never_exceed_buyer_budget and buyer_budget_inr is not None:
            budget_passed = net_price <= (buyer_budget_inr + 0.01)
            if not budget_passed:
                failed_checks.append("PRICE_EXCEEDS_BUYER_BUDGET")

        checks.append(DecisionCheckSchema(
            check_name="BUDGET_CHECK",
            passed=budget_passed,
            details={
                "net_price_inr": round(net_price, 2),
                "buyer_budget_inr": buyer_budget_inr,
            },
        ))

        # 5. PROTECTED PRODUCTS IMMUNITY
        protected_passed = True
        if requested_discount > 0.0:
            for item in proposal.proposed_items:
                if item.sku in merchant_policy.protected_products:
                    protected_passed = False
                    failed_checks.append(f"PROTECTED_SKU_DISCOUNT_PROHIBITED_{item.sku}")

        checks.append(DecisionCheckSchema(
            check_name="PROTECTED_PRODUCT_CHECK",
            passed=protected_passed,
            details={"protected_products": merchant_policy.protected_products},
        ))

        # FINAL DETERMINATION
        all_passed = (
            stock_passed
            and discount_passed
            and margin_passed
            and budget_passed
            and protected_passed
        )

        return GateResult(
            approved=all_passed,
            action=proposal.action if all_passed else "REJECT",
            gross_total_inr=round(gross_total, 2),
            discount_inr=round(discount_amount, 2),
            net_price_inr=round(net_price, 2),
            total_cost_inr=round(total_cost, 2),
            margin_percent=round(realized_margin, 2),
            discount_percent=requested_discount,
            failed_checks=failed_checks,
            checks=checks,
            drift_detected=drift_detected,
            replan_required=(not all_passed or drift_detected),
        )
