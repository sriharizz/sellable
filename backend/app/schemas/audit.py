from datetime import datetime
from typing import Optional, Dict, Any, Literal
from pydantic import BaseModel, ConfigDict

AuditActor = Literal["BUYER", "MERCHANT", "AGENT", "GATE", "RAZORPAY", "SYSTEM"]


class AuditEventCreate(BaseModel):
    session_id: Optional[str] = None
    actor: AuditActor
    event_type: str
    entity_id: Optional[str] = None
    payload: Dict[str, Any] = {}


class AuditEventResponse(AuditEventCreate):
    id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
