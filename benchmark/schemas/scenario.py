from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class BenchmarkScenarioItem(BaseModel):
    id: str
    title: str
    persona: str
    raw_query: str
    target_category: str
    budget_inr: Optional[float] = None
    hard_constraints: Dict[str, Any] = Field(default_factory=dict)
    is_adversarial: bool = False
    expected_action_sellable: str = "PROCEED"


class BenchmarkSuiteSchema(BaseModel):
    suite_name: str
    description: str
    scenarios: List[BenchmarkScenarioItem]
