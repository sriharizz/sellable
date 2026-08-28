from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_database_session
from app.schemas.audit import AuditEventResponse
from app.services.audit import AuditService

router = APIRouter(prefix="/audit", tags=["Audit Trail"])


@router.get("", response_model=List[AuditEventResponse])
async def list_audit_events(
    session_id: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_database_session),
):
    events = await AuditService.list_events(db, session_id=session_id, limit=limit)
    return events
