import pytest
from app.schemas.decision import DecisionProposal, ProposedItem
from app.schemas.policy import MerchantPolicyBase
from app.services.decision.gate import DeterministicFinancialGate


@pytest.mark.asyncio
async def test_deterministic_margin_calculation(db_session):
    policy = MerchantPolicyBase(
        min_margin_percent=22.0,
        max_discount_percent=10.0,
    )

    # Variant cost = 3000, price = 4000
    # Net Margin = (4000 - 3000) / 4000 = 25.0%
    proposal = DecisionProposal(
        session_id="sess_test",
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

    result = await DeterministicFinancialGate.evaluate_proposal(
        db=db_session,
        proposal=proposal,
        merchant_policy=policy,
        buyer_budget_inr=5000.0,
    )

    assert result.approved is True
    assert result.margin_percent == 25.0
    assert result.net_price_inr == 4000.0
    assert len(result.failed_checks) == 0


@pytest.mark.asyncio
async def test_margin_floor_violation_rejection(db_session):
    # Require 30% margin (Current product only provides 25%)
    policy = MerchantPolicyBase(
        min_margin_percent=30.0,
        max_discount_percent=10.0,
    )

    proposal = DecisionProposal(
        session_id="sess_test",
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

    result = await DeterministicFinancialGate.evaluate_proposal(
        db=db_session,
        proposal=proposal,
        merchant_policy=policy,
        buyer_budget_inr=5000.0,
    )

    assert result.approved is False
    assert "MARGIN_BELOW_MINIMUM_THRESHOLD" in result.failed_checks
