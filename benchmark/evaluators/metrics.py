from typing import List, Dict, Any
from app.schemas.benchmark import BenchmarkMetrics


class BenchmarkEvaluator:
    @staticmethod
    def calculate_metrics(
        mode: str,
        results: List[Dict[str, Any]],
    ) -> BenchmarkMetrics:
        total_missions = len(results)
        completed = [r for r in results if r["status"] == "COMPLETED"]
        completed_count = len(completed)
        
        total_revenue = sum(r["net_price_inr"] for r in completed)
        total_cost = sum(r["total_cost_inr"] for r in completed)
        total_profit = total_revenue - total_cost

        conversion_rate = (completed_count / total_missions * 100.0) if total_missions > 0 else 0.0
        average_aov = (total_revenue / completed_count) if completed_count > 0 else 0.0
        realized_margin = (total_profit / total_revenue * 100.0) if total_revenue > 0 else 0.0
        revenue_per_mission = (total_revenue / total_missions) if total_missions > 0 else 0.0
        
        rescued = sum(1 for r in completed if r.get("action") in ["BUNDLE", "SUBSTITUTE", "BOUNDED_CONCESSION"])
        violations = sum(1 for r in results if r.get("policy_violation", False))

        return BenchmarkMetrics(
            mode=mode,  # type: ignore
            total_missions=total_missions,
            completed_transactions=completed_count,
            conversion_rate_percent=round(conversion_rate, 2),
            total_revenue_inr=round(total_revenue, 2),
            total_profit_inr=round(total_profit, 2),
            average_aov_inr=round(average_aov, 2),
            realized_margin_percent=round(realized_margin, 2),
            revenue_per_mission_inr=round(revenue_per_mission, 2),
            policy_violations_count=violations,
            rescued_missions_count=rescued,
        )
