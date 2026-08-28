from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.buyer import Buyer, ShoppingSession, BuyerIntent
from app.schemas.buyer import ShoppingSessionCreate, BuyerIntentCreate
from app.schemas.policy import MerchantPolicyBase
from app.ai.providers import get_ai_provider
from app.services.audit import AuditService


class BuyerService:
    @staticmethod
    async def create_session(
        db: AsyncSession,
        merchant_id: str,
        buyer_name: str = "AI Buyer Agent",
        is_ai_agent: bool = True,
    ) -> ShoppingSession:
        buyer = Buyer(name=buyer_name, is_ai_agent=is_ai_agent)
        db.add(buyer)
        await db.flush()

        session = ShoppingSession(
            buyer_id=buyer.id,
            merchant_id=merchant_id,
            status="ACTIVE",
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)

        await AuditService.log_event(
            db=db,
            actor="BUYER",
            event_type="SESSION_CREATED",
            session_id=session.id,
            entity_id=session.id,
            payload={"merchant_id": merchant_id, "buyer_name": buyer_name},
        )
        return session

    @staticmethod
    async def process_intent(
        db: AsyncSession,
        session_id: str,
        raw_query: str,
    ) -> BuyerIntent:
        await AuditService.log_event(
            db=db,
            actor="BUYER",
            event_type="BUYER_INTENT_RECEIVED",
            session_id=session_id,
            payload={"raw_query": raw_query},
        )

        ai = get_ai_provider()
        extraction = await ai.extract_buyer_intent(raw_query)

        intent = BuyerIntent(
            session_id=session_id,
            raw_query=raw_query,
            target_categories=extraction.target_categories,
            max_budget_inr=extraction.max_budget_inr,
            hard_constraints=extraction.hard_constraints,
            soft_preferences=extraction.soft_preferences,
            urgency=extraction.urgency,
        )
        db.add(intent)
        await db.commit()
        await db.refresh(intent)

        await AuditService.log_event(
            db=db,
            actor="AGENT",
            event_type="INTENT_RESOLVED",
            session_id=session_id,
            entity_id=intent.id,
            payload={
                "target_categories": intent.target_categories,
                "max_budget_inr": intent.max_budget_inr,
                "hard_constraints": intent.hard_constraints,
            },
        )
        return intent

    @staticmethod
    async def get_session(
        db: AsyncSession,
        session_id: str,
    ) -> Optional[ShoppingSession]:
        query = select(ShoppingSession).where(ShoppingSession.id == session_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
