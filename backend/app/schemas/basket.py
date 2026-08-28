from datetime import datetime
from typing import List
from pydantic import BaseModel, ConfigDict


class BasketItemSchema(BaseModel):
    variant_id: str
    sku: str
    title: str
    unit_price_inr: float
    unit_cost_inr: float
    quantity: int = 1


class BasketResponse(BaseModel):
    id: str
    session_id: str
    status: str
    gross_total_inr: float
    discount_inr: float
    net_total_inr: float
    items: List[BasketItemSchema]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
