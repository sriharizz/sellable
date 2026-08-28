from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, ConfigDict


class OrderCreateRequest(BaseModel):
    session_id: str
    decision_id: str


class OrderResponse(BaseModel):
    id: str
    session_id: str
    decision_id: str
    razorpay_order_id: str
    amount_paise: int
    currency: str = "INR"
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaymentVerifyRequest(BaseModel):
    order_id: str
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class PaymentResponse(BaseModel):
    id: str
    order_id: str
    razorpay_payment_id: str
    amount_paise: int
    status: str
    verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WebhookPayload(BaseModel):
    event: str
    payload: Dict[str, Any]
