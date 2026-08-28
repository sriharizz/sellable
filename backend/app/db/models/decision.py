import uuid
from typing import List, Optional
from sqlalchemy import String, Float, Boolean, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, TimestampMixin


class Decision(Base, TimestampMixin):
    __tablename__ = "decisions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"dec_{uuid.uuid4().hex[:12]}")
    session_id: Mapped[str] = mapped_column(String(64), ForeignKey("shopping_sessions.id"), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(32), nullable=False)  # PROCEED, BUNDLE, SUBSTITUTE, RECONFIGURE, BOUNDED_CONCESSION, REJECT
    status: Mapped[str] = mapped_column(String(32), default="PROPOSED", nullable=False)  # PROPOSED, VALIDATING, APPROVED, REJECTED, EXECUTED
    
    proposed_items: Mapped[dict] = mapped_column(JSON, default=list, nullable=False)
    gross_total_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    discount_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    net_price_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_cost_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    margin_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    discount_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    reason_codes: Mapped[Optional[dict]] = mapped_column(JSON, default=list, nullable=False)
    explanation: Mapped[str] = mapped_column(String(2000), default="", nullable=False)

    # Relationships
    session: Mapped["ShoppingSession"] = relationship("ShoppingSession", back_populates="decisions")
    checks: Mapped[List["DecisionCheck"]] = relationship("DecisionCheck", back_populates="decision", cascade="all, delete-orphan")
    interventions: Mapped[List["Intervention"]] = relationship("Intervention", back_populates="decision", cascade="all, delete-orphan")


class DecisionCheck(Base, TimestampMixin):
    __tablename__ = "decision_checks"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"chk_{uuid.uuid4().hex[:12]}")
    decision_id: Mapped[str] = mapped_column(String(64), ForeignKey("decisions.id"), nullable=False, index=True)
    check_name: Mapped[str] = mapped_column(String(64), nullable=False)  # BUDGET, INVENTORY, MARGIN, DISCOUNT, POLICY
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    details: Mapped[Optional[dict]] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    decision: Mapped["Decision"] = relationship("Decision", back_populates="checks")


class Intervention(Base, TimestampMixin):
    __tablename__ = "interventions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"intv_{uuid.uuid4().hex[:12]}")
    decision_id: Mapped[str] = mapped_column(String(64), ForeignKey("decisions.id"), nullable=False, index=True)
    intervention_type: Mapped[str] = mapped_column(String(64), nullable=False)  # CLARIFICATION, COMPARISON, VISUAL_EVIDENCE, COMPATIBILITY
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    decision: Mapped["Decision"] = relationship("Decision", back_populates="interventions")
