from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_database_session, get_current_merchant
from app.db.models.merchant import Merchant
from app.schemas.merchant import MerchantResponse
from app.schemas.policy import (
    MerchantPolicyResponse,
    MerchantPolicyUpdate,
    NaturalLanguagePolicyRequest,
)
from app.services.policy import PolicyService

router = APIRouter(prefix="/merchants", tags=["Merchants"])


@router.get("/me", response_model=MerchantResponse)
async def get_my_merchant(merchant: Merchant = Depends(get_current_merchant)):
    return merchant


@router.get("/me/policy", response_model=MerchantPolicyResponse)
async def get_merchant_policy(
    merchant: Merchant = Depends(get_current_merchant),
    db: AsyncSession = Depends(get_database_session),
):
    policy = await PolicyService.get_active_policy(db, merchant.id)
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@router.put("/me/policy", response_model=MerchantPolicyResponse)
async def update_merchant_policy(
    policy_in: MerchantPolicyUpdate,
    merchant: Merchant = Depends(get_current_merchant),
    db: AsyncSession = Depends(get_database_session),
):
    policy = await PolicyService.create_or_update_policy(db, merchant.id, policy_in)
    return policy


@router.post("/me/policy/compile", response_model=MerchantPolicyResponse)
async def compile_natural_language_policy(
    request: NaturalLanguagePolicyRequest,
    merchant: Merchant = Depends(get_current_merchant),
    db: AsyncSession = Depends(get_database_session),
):
    policy = await PolicyService.compile_from_natural_language(
        db, merchant.id, request.natural_language_text
    )
    return policy
