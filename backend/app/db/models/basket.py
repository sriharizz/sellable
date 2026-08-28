import uuid
from typing import List
from sqlalchemy import String, Float, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, TimestampMixin


class Basket(Base, TimestampMixin):
    __tablename__ = "baskets"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"bsk_{uuid.uuid4().hex[:12]}")
    session_id: Mapped[str] = mapped_column(String(64), ForeignKey("shopping_sessions.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), default="DRAFT", nullable=False)  # DRAFT, FINALIZED, ORDERED
    gross_total_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    discount_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    net_total_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationships
    session: Mapped["ShoppingSession"] = relationship("ShoppingSession", back_populates="baskets")
    items: Mapped[List["BasketItem"]] = relationship("BasketItem", back_populates="basket", cascade="all, delete-orphan")


class BasketItem(Base, TimestampMixin):
    __tablename__ = "basket_items"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"bi_{uuid.uuid4().hex[:12]}")
    basket_id: Mapped[str] = mapped_column(String(64), ForeignKey("baskets.id"), nullable=False, index=True)
    variant_id: Mapped[str] = mapped_column(String(64), ForeignKey("product_variants.id"), nullable=False)
    sku: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    unit_price_inr: Mapped[float] = mapped_column(Float, nullable=False)
    unit_cost_inr: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Relationships
    basket: Mapped["Basket"] = relationship("Basket", back_populates="items")
