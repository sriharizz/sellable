from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_database_session, get_current_merchant
from app.db.models.merchant import Merchant
from app.schemas.benchmark import MerchantRecommendationSchema
from app.services.merchant import MerchantService

router = APIRouter(prefix="/recommendations", tags=["Merchant Recommendations & Loop"])


@router.get("", response_model=List[MerchantRecommendationSchema])
async def list_recommendations(
    merchant: Merchant = Depends(get_current_merchant),
    db: AsyncSession = Depends(get_database_session),
):
    return await MerchantService.get_recommendations(db, merchant.id)


@router.post("/{rec_id}/apply")
async def apply_recommendation(
    rec_id: str,
    db: AsyncSession = Depends(get_database_session),
):
    try:
        return await MerchantService.apply_recommendation(db, rec_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
