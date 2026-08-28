from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_database_session, get_current_merchant
from app.db.models.merchant import Merchant
from app.schemas.buyer import (
    ShoppingSessionCreate,
    ShoppingSessionResponse,
    BuyerIntentCreate,
    BuyerIntentResponse,
)
from app.services.buyer import BuyerService
from app.services.decision import DecisionEngine
from app.schemas.decision import DecisionResponse

router = APIRouter(prefix="/sessions", tags=["Sessions & Intent"])


@router.post("", response_model=ShoppingSessionResponse)
async def create_session(
    session_in: ShoppingSessionCreate,
    db: AsyncSession = Depends(get_database_session),
):
    session = await BuyerService.create_session(
        db,
        merchant_id=session_in.merchant_id,
        buyer_name=session_in.buyer_name or "AI Buyer Agent",
        is_ai_agent=session_in.is_ai_agent,
    )
    return session


@router.post("/{session_id}/intent", response_model=DecisionResponse)
async def submit_intent_and_decide(
    session_id: str,
    intent_in: BuyerIntentCreate,
    db: AsyncSession = Depends(get_database_session),
):
    session = await BuyerService.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Shopping session not found")

    # 1. Process intent
    intent = await BuyerService.process_intent(db, session_id, intent_in.raw_query)

    # 2. Trigger commercial decision engine
    decision = await DecisionEngine.process_commercial_decision(
        db=db,
        session_id=session_id,
        intent=intent,
        merchant_id=session.merchant_id,
    )
    return decision
