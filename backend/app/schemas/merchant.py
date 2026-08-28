from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class MerchantBase(BaseModel):
    name: str
    currency: str = "INR"
    is_active: bool = True


class MerchantCreate(MerchantBase):
    pass


class MerchantUpdate(BaseModel):
    name: Optional[str] = None
    currency: Optional[str] = None
    is_active: Optional[bool] = None


class MerchantResponse(MerchantBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
