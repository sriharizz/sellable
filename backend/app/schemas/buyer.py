from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class BuyerIntentBase(BaseModel):
    raw_query: str
    target_categories: List[str] = Field(default_factory=list)
    max_budget_inr: Optional[float] = None
    hard_constraints: Dict[str, Any] = Field(default_factory=dict)
    soft_preferences: Dict[str, Any] = Field(default_factory=dict)
    urgency: Literal["LOW", "MEDIUM", "HIGH"] = "MEDIUM"


class BuyerIntentCreate(BaseModel):
    session_id: str
    raw_query: str


class BuyerIntentResponse(BuyerIntentBase):
    id: str
    session_id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ShoppingSessionCreate(BaseModel):
    merchant_id: str
    buyer_name: Optional[str] = "AI Buyer Agent"
    is_ai_agent: bool = True


class ShoppingSessionResponse(BaseModel):
    id: str
    buyer_id: str
    merchant_id: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
