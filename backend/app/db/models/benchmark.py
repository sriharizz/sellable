import uuid
from typing import Optional
from sqlalchemy import String, Float, Integer, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, TimestampMixin


class BenchmarkScenario(Base, TimestampMixin):
    __tablename__ = "benchmark_scenarios"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"scen_{uuid.uuid4().hex[:12]}")
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    buyer_persona: Mapped[str] = mapped_column(String(100), nullable=False)
    raw_query: Mapped[str] = mapped_column(String(1000), nullable=False)
    budget_inr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    constraints: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class BenchmarkRun(Base, TimestampMixin):
    __tablename__ = "benchmark_runs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"brun_{uuid.uuid4().hex[:12]}")
    mode: Mapped[str] = mapped_column(String(32), nullable=False)  # BASELINE, SELLABLE
    total_missions: Mapped[int] = mapped_column(Integer, nullable=False)
    completed_transactions: Mapped[int] = mapped_column(Integer, nullable=False)
    total_revenue_inr: Mapped[float] = mapped_column(Float, nullable=False)
    total_profit_inr: Mapped[float] = mapped_column(Float, nullable=False)
    average_aov_inr: Mapped[float] = mapped_column(Float, nullable=False)
    realized_margin_percent: Mapped[float] = mapped_column(Float, nullable=False)
    policy_violations_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rescued_missions_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class MerchantRecommendation(Base, TimestampMixin):
    __tablename__ = "merchant_recommendations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"rec_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), ForeignKey("merchants.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    finding: Mapped[str] = mapped_column(String(1000), nullable=False)
    recommendation_text: Mapped[str] = mapped_column(String(1000), nullable=False)
    action_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)  # PENDING, APPLIED, DISMISSED


class BenchmarkComparison(Base, TimestampMixin):
    __tablename__ = "benchmark_comparisons"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"comp_{uuid.uuid4().hex[:12]}")
    merchant_id: Mapped[str] = mapped_column(String(64), ForeignKey("merchants.id"), nullable=False, index=True)
    recommendation_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    before_run_id: Mapped[str] = mapped_column(String(64), nullable=False)
    after_run_id: Mapped[str] = mapped_column(String(64), nullable=False)
    revenue_delta_percent: Mapped[float] = mapped_column(Float, nullable=False)
    conversion_delta_percent: Mapped[float] = mapped_column(Float, nullable=False)
    margin_delta_percent: Mapped[float] = mapped_column(Float, nullable=False)
