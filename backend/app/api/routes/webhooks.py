from fastapi import APIRouter, Request, Header, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_database_session
from app.core.security import verify_razorpay_webhook_signature
from app.db.models.transaction import WebhookEvent
from app.services.audit import AuditService
from app.core.logging import logger

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


@router.post("/razorpay")
async def handle_razorpay_webhook(
    request: Request,
    x_razorpay_signature: str = Header(None),
    db: AsyncSession = Depends(get_database_session),
):
    raw_body = await request.body()
    
    # In production, verify signature:
    if x_razorpay_signature:
        is_valid = verify_razorpay_webhook_signature(raw_body, x_razorpay_signature)
        if not is_valid:
            logger.warning("Invalid Razorpay webhook signature received")
            raise HTTPException(status_code=400, detail="Invalid signature")

    payload = await request.json()
    event_type = payload.get("event", "unknown")
    event_id = payload.get("id", f"wh_{raw_body.__hash__()}")

    event = WebhookEvent(
        event_id=str(event_id),
        event_type=event_type,
        payload=payload,
        processed=True,
    )
    db.add(event)
    await db.commit()

    await AuditService.log_event(
        db=db,
        actor="RAZORPAY",
        event_type=f"WEBHOOK_{event_type.upper().replace('.', '_')}",
        payload={"event_id": event_id, "event": event_type},
    )

    return {"status": "received"}
