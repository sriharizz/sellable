from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict, Field


class DeliveryRuleSchema(BaseModel):
    pincode_zone: str = "NATIONAL"
    estimated_days: int = 3
    shipping_cost_inr: float = 0.0


class ProductVariantBase(BaseModel):
    sku: str
    title: str
    attributes: Dict[str, Any] = Field(default_factory=dict)
    price_inr: float = Field(ge=0.0)
    cost_inr: float = Field(ge=0.0)
    is_active: bool = True


class ProductVariantCreate(ProductVariantBase):
    available_units: int = Field(ge=0, default=10)


class ProductVariantResponse(ProductVariantBase):
    id: str
    product_id: str
    available_units: int = 0
    reserved_units: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductBase(BaseModel):
    title: str
    description: str = ""
    category: str
    tags: List[str] = Field(default_factory=list)
    base_price_inr: float = Field(ge=0.0)
    cost_inr: float = Field(ge=0.0)
    image_url: Optional[str] = None
    is_active: bool = True


class ProductCreate(ProductBase):
    merchant_id: str
    variants: List[ProductVariantCreate] = Field(default_factory=list)
    delivery_rules: List[DeliveryRuleSchema] = Field(default_factory=list)


class ProductResponse(ProductBase):
    id: str
    merchant_id: str
    variants: List[ProductVariantResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
