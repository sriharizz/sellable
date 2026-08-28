from datetime import datetime
from typing import Optional, List, Literal
from pydantic import BaseModel, ConfigDict, Field

PolicyObjective = Literal[
    "PROFITABLE_CONVERSION",
    "AOV_MAXIMIZATION",
    "MARGIN_PROTECTION",
    "INVENTORY_CLEARANCE",
]


class BundleRule(BaseModel):
    trigger_category: str
    complement_category: str
    bundle_discount_percent: float = Field(ge=0.0, le=50.0, default=5.0)
    min_combined_margin_percent: float = Field(ge=0.0, le=100.0, default=20.0)


class MerchantPolicyBase(BaseModel):
    objective: PolicyObjective = "PROFITABLE_CONVERSION"
    min_margin_percent: float = Field(ge=0.0, le=100.0, default=20.0)
    max_discount_percent: float = Field(ge=0.0, le=50.0, default=10.0)
    never_exceed_buyer_budget: bool = True
    prefer_in_stock: bool = True
    prefer_bundles: bool = True
    protected_products: List[str] = Field(default_factory=list)
    bundle_rules: List[BundleRule] = Field(default_factory=list)
    is_active: bool = True


class MerchantPolicyCreate(MerchantPolicyBase):
    merchant_id: str


class MerchantPolicyUpdate(BaseModel):
    objective: Optional[PolicyObjective] = None
    min_margin_percent: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    max_discount_percent: Optional[float] = Field(default=None, ge=0.0, le=50.0)
    never_exceed_buyer_budget: Optional[bool] = None
    prefer_in_stock: Optional[bool] = None
    prefer_bundles: Optional[bool] = None
    protected_products: Optional[List[str]] = None
    bundle_rules: Optional[List[BundleRule]] = None
    is_active: Optional[bool] = None


class MerchantPolicyResponse(MerchantPolicyBase):
    id: str
    merchant_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NaturalLanguagePolicyRequest(BaseModel):
    natural_language_text: str
