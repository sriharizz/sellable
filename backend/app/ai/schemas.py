from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field


class BuyerIntentExtraction(BaseModel):
    target_categories: List[str] = Field(default_factory=list)
    max_budget_inr: Optional[float] = None
    hard_constraints: Dict[str, Any] = Field(default_factory=dict)
    soft_preferences: Dict[str, Any] = Field(default_factory=dict)
    urgency: Literal["LOW", "MEDIUM", "HIGH"] = "MEDIUM"


class PolicyCompilationItem(BaseModel):
    objective: Literal["PROFITABLE_CONVERSION", "AOV_MAXIMIZATION", "MARGIN_PROTECTION", "INVENTORY_CLEARANCE"]
    min_margin_percent: float = Field(ge=0.0, le=100.0)
    max_discount_percent: float = Field(ge=0.0, le=100.0)
    never_exceed_buyer_budget: bool = True
    prefer_in_stock: bool = True
    prefer_bundles: bool = True
    protected_products: List[str] = Field(default_factory=list)


class StrategyProposedItem(BaseModel):
    sku: str
    quantity: int = 1


class StrategyProposal(BaseModel):
    action: Literal["PROCEED", "BUNDLE", "SUBSTITUTE", "RECONFIGURE", "BOUNDED_CONCESSION", "REJECT"]
    selected_items: List[StrategyProposedItem] = Field(default_factory=list)
    suggested_discount_percent: float = Field(ge=0.0, le=100.0, default=0.0)
    reason_codes: List[str] = Field(default_factory=list)
    rationale: str = ""
