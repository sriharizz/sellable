from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, ConfigDict, Field

DecisionAction = Literal[
    "PROCEED",
    "BUNDLE",
    "SUBSTITUTE",
    "RECONFIGURE",
    "BOUNDED_CONCESSION",
    "REJECT",
]

DecisionStatus = Literal[
    "PROPOSED",
    "VALIDATING",
    "APPROVED",
    "REJECTED",
    "EXECUTED",
]


class ProposedItem(BaseModel):
    variant_id: str
    sku: str
    title: str
    unit_price_inr: float
    unit_cost_inr: float
    quantity: int = 1


class DecisionCheckSchema(BaseModel):
    check_name: str
    passed: bool
    details: Dict[str, Any] = Field(default_factory=dict)


class DecisionProposal(BaseModel):
    session_id: str
    action: DecisionAction
    proposed_items: List[ProposedItem]
    suggested_discount_percent: float = Field(ge=0.0, le=100.0, default=0.0)
    reason_codes: List[str] = Field(default_factory=list)
    explanation: str = ""


class GateResult(BaseModel):
    approved: bool
    action: DecisionAction
    gross_total_inr: float
    discount_inr: float
    net_price_inr: float
    total_cost_inr: float
    margin_percent: float
    discount_percent: float
    failed_checks: List[str] = Field(default_factory=list)
    checks: List[DecisionCheckSchema] = Field(default_factory=list)
    drift_detected: bool = False
    replan_required: bool = False


class DecisionResponse(BaseModel):
    id: str
    session_id: str
    action: DecisionAction
    status: DecisionStatus
    proposed_items: List[ProposedItem]
    gross_total_inr: float
    discount_inr: float
    net_price_inr: float
    total_cost_inr: float
    margin_percent: float
    discount_percent: float
    reason_codes: List[str]
    explanation: str
    checks: List[DecisionCheckSchema] = Field(default_factory=list)
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
