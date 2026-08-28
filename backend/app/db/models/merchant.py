import uuid
from typing import List, Optional
from sqlalchemy import String, Float, Boolean, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, TimestampMixin


class Merchant(Base, TimestampMixin):
    __tablename__ = "merchants"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"m_{uuid.uuid4().hex[:12]}")
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="INR", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    policies: Mapped[List["MerchantPolicy"]] = relationship("MerchantPolicy", back_populates="merchant", cascade="all, delete-orphan")
    products: Mapped[List["Product"]] = relationship("Product", back_populates="merchant", cascade="all, delete-orphan")


class MerchantPolicy(Base, TimestampMixin):
    __tablename__ = "merchant_policies"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"pol_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), ForeignKey("merchants.id"), nullable=False, index=True)
    objective: Mapped[str] = mapped_column(String(64), default="PROFITABLE_CONVERSION", nullable=False)
    min_margin_percent: Mapped[float] = mapped_column(Float, default=20.0, nullable=False)
    max_discount_percent: Mapped[float] = mapped_column(Float, default=10.0, nullable=False)
    never_exceed_buyer_budget: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    prefer_in_stock: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    prefer_bundles: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    protected_products: Mapped[Optional[dict]] = mapped_column(JSON, default=list, nullable=False)
    bundle_rules: Mapped[Optional[dict]] = mapped_column(JSON, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    merchant: Mapped["Merchant"] = relationship("Merchant", back_populates="policies")
