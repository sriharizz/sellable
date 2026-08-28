from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, ConfigDict


class BenchmarkScenarioSchema(BaseModel):
    id: str
    title: str
    buyer_persona: str
    raw_query: str
    budget_inr: Optional[float] = None
    constraints: Dict[str, Any] = {}


class BenchmarkMetrics(BaseModel):
    mode: Literal["BASELINE", "SELLABLE"]
    total_missions: int
    completed_transactions: int
    conversion_rate_percent: float
    total_revenue_inr: float
    total_profit_inr: float
    average_aov_inr: float
    realized_margin_percent: float
    revenue_per_mission_inr: float
    policy_violations_count: int = 0
    rescued_missions_count: int = 0


class BenchmarkRunResponse(BenchmarkMetrics):
    id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MerchantRecommendationSchema(BaseModel):
    id: str
    merchant_id: str
    title: str
    finding: str
    recommendation_text: str
    action_payload: Dict[str, Any]
    status: Literal["PENDING", "APPLIED", "DISMISSED"] = "PENDING"
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BenchmarkComparisonResponse(BaseModel):
    id: str
    merchant_id: str
    recommendation_id: Optional[str] = None
    before_metrics: BenchmarkMetrics
    after_metrics: BenchmarkMetrics
    revenue_delta_percent: float
    conversion_delta_percent: float
    margin_delta_percent: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
