import uuid
from typing import List, Optional
from sqlalchemy import String, Float, Boolean, Integer, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, TimestampMixin


class Product(Base, TimestampMixin):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"prod_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), ForeignKey("merchants.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), default="", nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    tags: Mapped[Optional[dict]] = mapped_column(JSON, default=list, nullable=False)
    base_price_inr: Mapped[float] = mapped_column(Float, nullable=False)
    cost_inr: Mapped[float] = mapped_column(Float, nullable=False)
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    merchant: Mapped["Merchant"] = relationship("Merchant", back_populates="products")
    variants: Mapped[List["ProductVariant"]] = relationship("ProductVariant", back_populates="product", cascade="all, delete-orphan")
    delivery_rules: Mapped[List["DeliveryRule"]] = relationship("DeliveryRule", back_populates="product", cascade="all, delete-orphan")


class ProductVariant(Base, TimestampMixin):
    __tablename__ = "product_variants"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"var_{uuid.uuid4().hex[:12]}")
    product_id: Mapped[str] = mapped_column(String(64), ForeignKey("products.id"), nullable=False, index=True)
    sku: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    attributes: Mapped[Optional[dict]] = mapped_column(JSON, default=dict, nullable=False)
    price_inr: Mapped[float] = mapped_column(Float, nullable=False)
    cost_inr: Mapped[float] = mapped_column(Float, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    product: Mapped["Product"] = relationship("Product", back_populates="variants")
    inventory: Mapped[Optional["Inventory"]] = relationship("Inventory", back_populates="variant", uselist=False, cascade="all, delete-orphan")


class Inventory(Base, TimestampMixin):
    __tablename__ = "inventories"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"inv_{uuid.uuid4().hex[:12]}")
    variant_id: Mapped[str] = mapped_column(String(64), ForeignKey("product_variants.id"), unique=True, nullable=False)
    available_units: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reserved_units: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    variant: Mapped["ProductVariant"] = relationship("ProductVariant", back_populates="inventory")


class DeliveryRule(Base, TimestampMixin):
    __tablename__ = "delivery_rules"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"del_{uuid.uuid4().hex[:12]}")
    product_id: Mapped[str] = mapped_column(String(64), ForeignKey("products.id"), nullable=False, index=True)
    pincode_zone: Mapped[str] = mapped_column(String(32), default="NATIONAL", nullable=False)
    estimated_days: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    shipping_cost_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationships
    product: Mapped["Product"] = relationship("Product", back_populates="delivery_rules")
