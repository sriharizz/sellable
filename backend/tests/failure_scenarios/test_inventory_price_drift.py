import pytest
from sqlalchemy import select
from app.db.models.catalog import Inventory
from app.schemas.decision import DecisionProposal, ProposedItem
from app.schemas.policy import MerchantPolicyBase
from app.services.decision.gate import DeterministicFinancialGate


@pytest.mark.asyncio
async def test_hero_failure_inventory_drift_interception(db_session):
    policy = MerchantPolicyBase(
        min_margin_percent=20.0,
        max_discount_percent=10.0,
    )

    proposal = DecisionProposal(
        session_id="sess_drift_test",
        action="PROCEED",
        proposed_items=[
            ProposedItem(
                variant_id="var_test_01",
                sku="SKU-TEST-01",
                title="Test Variant",
                unit_price_inr=4000.0,
                unit_cost_inr=3000.0,
                quantity=1,
            )
        ],
        suggested_discount_percent=0.0,
    )

    # 1. First Gate Check: Stock = 5 -> APPROVED
    initial_check = await DeterministicFinancialGate.evaluate_proposal(
        db=db_session,
        proposal=proposal,
        merchant_policy=policy,
        buyer_budget_inr=5000.0,
    )
    assert initial_check.approved is True

    # 2. SIMULATE SUDDEN INVENTORY DEPLETION (Another buyer purchases remaining stock)
    inv_query = select(Inventory).where(Inventory.variant_id == "var_test_01")
    inv_res = await db_session.execute(inv_query)
    inv = inv_res.scalar_one()
    inv.available_units = 0
    await db_session.commit()

    # 3. Second Gate Check before Checkout: Gate re-reads atomic live state -> BLOCKED
    drift_check = await DeterministicFinancialGate.evaluate_proposal(
        db=db_session,
        proposal=proposal,
        merchant_policy=policy,
        buyer_budget_inr=5000.0,
    )

    assert drift_check.approved is False
    assert drift_check.drift_detected is True
    assert drift_check.replan_required is True
    assert "OUT_OF_STOCK_SKU-TEST-01" in drift_check.failed_checks
