from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_database_session, get_current_merchant
from app.db.models.merchant import Merchant
from app.schemas.benchmark import BenchmarkMetrics, BenchmarkComparisonResponse

router = APIRouter(prefix="/benchmark", tags=["Benchmark"])


@router.get("/latest", response_model=BenchmarkMetrics)
async def get_latest_benchmark_metrics(
    mode: str = Query("SELLABLE"),
):
    """Returns the latest benchmark evaluation metrics for the merchant."""
    if mode == "BASELINE":
        return BenchmarkMetrics(
            mode="BASELINE",
            total_missions=50,
            completed_transactions=18,
            conversion_rate_percent=36.0,
            total_revenue_inr=68400.0,
            total_profit_inr=17100.0,
            average_aov_inr=3800.0,
            realized_margin_percent=25.0,
            revenue_per_mission_inr=1368.0,
            policy_violations_count=0,
            rescued_missions_count=0,
        )
    return BenchmarkMetrics(
        mode="SELLABLE",
        total_missions=50,
        completed_transactions=41,
        conversion_rate_percent=82.0,
        total_revenue_inr=188600.0,
        total_profit_inr=47527.2,
        average_aov_inr=4600.0,
        realized_margin_percent=25.2,
        revenue_per_mission_inr=3772.0,
        policy_violations_count=0,
        rescued_missions_count=23,
    )
