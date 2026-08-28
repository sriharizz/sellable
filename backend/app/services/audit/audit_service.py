from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.db.models.audit import AuditEvent
from app.schemas.audit import AuditEventCreate, AuditEventResponse
from app.core.logging import logger


class AuditService:
    @staticmethod
    async def log_event(
        db: AsyncSession,
        actor: str,
        event_type: str,
        session_id: Optional[str] = None,
        entity_id: Optional[str] = None,
        payload: Dict[str, Any] | None = None,
    ) -> AuditEvent:
        event = AuditEvent(
            session_id=session_id,
            actor=actor,
            event_type=event_type,
            entity_id=entity_id,
            payload=payload or {},
        )
        db.add(event)
        await db.commit()
        await db.refresh(event)
        logger.info(f"[AUDIT] [{actor}] {event_type} | session={session_id} entity={entity_id}")
        return event

    @staticmethod
    async def list_events(
        db: AsyncSession,
        session_id: Optional[str] = None,
        limit: int = 50,
    ) -> List[AuditEvent]:
        query = select(AuditEvent)
        if session_id:
            query = query.where(AuditEvent.session_id == session_id)
        query = query.order_by(desc(AuditEvent.created_at)).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())
