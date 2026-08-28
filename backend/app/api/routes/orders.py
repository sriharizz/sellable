from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.dependencies import get_database_session
from app.db.models.decision import Decision
from app.db.models.transaction import Order, Payment
from app.schemas.transaction import (
    OrderCreateRequest,
    OrderResponse,
    PaymentVerifyRequest,
    PaymentResponse,
)
from app.razorpay import razorpay_client, RazorpayOrderCreatePayload
from app.core.security import verify_razorpay_signature
from app.services.audit import AuditService

router = APIRouter(prefix="/orders", tags=["Orders & Payments"])


@router.post("", response_model=OrderResponse)
async def create_razorpay_order(
    request: OrderCreateRequest,
    db: AsyncSession = Depends(get_database_session),
):
    query = select(Decision).where(Decision.id == request.decision_id)
    result = await db.execute(query)
    decision = result.scalar_one_or_none()

    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")

    if decision.status != "APPROVED":
        raise HTTPException(
            status_code=400,
            detail=f"Cannot checkout unapproved decision (Status: {decision.status})",
        )

    # Convert Net INR to Paise
    amount_paise = int(round(decision.net_price_inr * 100))

    # Call Razorpay Test Mode via Adapter
    rzp_payload = RazorpayOrderCreatePayload(
        amount=amount_paise,
        currency="INR",
        receipt=f"rcpt_{decision.id}",
        notes={
            "session_id": request.session_id,
            "decision_id": decision.id,
            "action": decision.action,
        },
    )
    rzp_order = await razorpay_client.create_order(rzp_payload)

    # Persist Order
    order = Order(
        session_id=request.session_id,
        decision_id=decision.id,
        razorpay_order_id=rzp_order.id,
        amount_paise=amount_paise,
        currency="INR",
        status="CREATED",
    )
    db.add(order)
    decision.status = "EXECUTED"
    await db.commit()
    await db.refresh(order)

    await AuditService.log_event(
        db=db,
        actor="RAZORPAY",
        event_type="RAZORPAY_ORDER_CREATED",
        session_id=request.session_id,
        entity_id=order.id,
        payload={"razorpay_order_id": rzp_order.id, "amount_paise": amount_paise},
    )

    return order


@router.post("/verify-payment", response_model=PaymentResponse)
async def verify_payment(
    req: PaymentVerifyRequest,
    db: AsyncSession = Depends(get_database_session),
):
    query = select(Order).where(Order.id == req.order_id)
    result = await db.execute(query)
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # In mock mode or real signature verification
    is_valid = verify_razorpay_signature(
        order_id=req.razorpay_order_id,
        payment_id=req.razorpay_payment_id,
        signature=req.razorpay_signature,
    )

    payment = Payment(
        order_id=order.id,
        razorpay_payment_id=req.razorpay_payment_id,
        razorpay_signature=req.razorpay_signature,
        amount_paise=order.amount_paise,
        status="CAPTURED" if is_valid else "FAILED",
        verified=is_valid,
    )
    db.add(payment)
    if is_valid:
        order.status = "PAID"

    await db.commit()
    await db.refresh(payment)

    await AuditService.log_event(
        db=db,
        actor="RAZORPAY",
        event_type="PAYMENT_CONFIRMED" if is_valid else "PAYMENT_FAILED",
        session_id=order.session_id,
        entity_id=payment.id,
        payload={"verified": is_valid, "razorpay_payment_id": req.razorpay_payment_id},
    )

    return payment
