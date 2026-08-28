import uuid
from typing import List, Optional
from sqlalchemy import String, Boolean, Float, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, TimestampMixin


class Buyer(Base, TimestampMixin):
    __tablename__ = "buyers"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"buyer_{uuid.uuid4().hex[:12]}")
    name: Mapped[str] = mapped_column(String(255), default="AI Buyer Agent", nullable=False)
    is_ai_agent: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    sessions: Mapped[List["ShoppingSession"]] = relationship("ShoppingSession", back_populates="buyer", cascade="all, delete-orphan")


class ShoppingSession(Base, TimestampMixin):
    __tablename__ = "shopping_sessions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"sess_{uuid.uuid4().hex[:12]}")
    buyer_id: Mapped[str] = mapped_column(String(64), ForeignKey("buyers.id"), nullable=False, index=True)
    merchant_id: Mapped[str] = mapped_column(String(64), ForeignKey("merchants.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE", nullable=False)  # ACTIVE, CHECKOUT_INITIATED, COMPLETED, ABANDONED

    # Relationships
    buyer: Mapped["Buyer"] = relationship("Buyer", back_populates="sessions")
    intents: Mapped[List["BuyerIntent"]] = relationship("BuyerIntent", back_populates="session", cascade="all, delete-orphan")
    decisions: Mapped[List["Decision"]] = relationship("Decision", back_populates="session", cascade="all, delete-orphan")
    baskets: Mapped[List["Basket"]] = relationship("Basket", back_populates="session", cascade="all, delete-orphan")
    orders: Mapped[List["Order"]] = relationship("Order", back_populates="session", cascade="all, delete-orphan")


class BuyerIntent(Base, TimestampMixin):
    __tablename__ = "buyer_intents"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"intent_{uuid.uuid4().hex[:12]}")
    session_id: Mapped[str] = mapped_column(String(64), ForeignKey("shopping_sessions.id"), nullable=False, index=True)
    raw_query: Mapped[str] = mapped_column(String(1000), nullable=False)
    target_categories: Mapped[Optional[dict]] = mapped_column(JSON, default=list, nullable=False)
    max_budget_inr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    hard_constraints: Mapped[Optional[dict]] = mapped_column(JSON, default=dict, nullable=False)
    soft_preferences: Mapped[Optional[dict]] = mapped_column(JSON, default=dict, nullable=False)
    urgency: Mapped[str] = mapped_column(String(16), default="MEDIUM", nullable=False)

    # Relationships
    session: Mapped["ShoppingSession"] = relationship("ShoppingSession", back_populates="intents")
