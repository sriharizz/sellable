from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class RazorpayOrderCreatePayload(BaseModel):
    amount: int = Field(gt=0, description="Amount in paise (1 INR = 100 paise)")
    currency: str = "INR"
    receipt: str
    notes: Dict[str, Any] = Field(default_factory=dict)


class RazorpayOrderResponse(BaseModel):
    id: str
    entity: str = "order"
    amount: int
    amount_paid: int = 0
    amount_due: int
    currency: str = "INR"
    receipt: str
    status: str
    attempts: int = 0
    notes: Dict[str, Any] = Field(default_factory=dict)
    created_at: int


class RazorpayPaymentDetails(BaseModel):
    id: str
    entity: str = "payment"
    amount: int
    currency: str = "INR"
    status: str
    order_id: str
    method: Optional[str] = None
    captured: bool = False
    description: Optional[str] = None
    email: Optional[str] = None
    contact: Optional[str] = None
    created_at: int
