from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ORMRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class ObjectiveIn(BaseModel):
    project_id: int
    level: str = Field(default="specific", max_length=30)
    title: str = Field(min_length=3, max_length=300)
    description: str | None = None

class ActivityIn(BaseModel):
    project_id: int
    objective_id: int | None = None
    title: str = Field(min_length=3, max_length=300)
    description: str | None = None
    responsible: str | None = None
    start_date: str | None = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    end_date: str | None = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")

class BudgetLineIn(BaseModel):
    project_id: int
    activity_id: int | None = None
    label: str = Field(min_length=2, max_length=300)
    category: str = "other"
    quantity: float = Field(default=1, gt=0)
    unit_cost: float = Field(default=0, ge=0)
    currency: str = Field(default="DJF", min_length=3, max_length=3)
    funding_source: str | None = None

class IndicatorIn(BaseModel):
    project_id: int
    code: str | None = None
    name: str = Field(min_length=3, max_length=300)
    definition: str | None = None
    unit: str = "number"
    baseline: float | None = None
    target: float | None = None
    frequency: str = "quarterly"
    source: str | None = None

class ObservationIn(BaseModel):
    indicator_id: int
    value: float
    observed_at: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    source_reference: str | None = None
    entered_by: str | None = None

class RiskIn(BaseModel):
    project_id: int
    title: str = Field(min_length=3, max_length=300)
    description: str | None = None
    probability: int = Field(default=1, ge=1, le=5)
    impact: int = Field(default=1, ge=1, le=5)
    mitigation: str | None = None
    owner: str | None = None

class AIProposalIn(BaseModel):
    project_id: int
    module: str = Field(min_length=2, max_length=80)
    proposal_type: str = Field(min_length=2, max_length=80)
    content: str = Field(min_length=1)
    sources: str | None = None

class AIReviewIn(BaseModel):
    decision: str = Field(pattern="^(accepted|rejected)$")
    reviewer: str = Field(min_length=2, max_length=200)
    comment: str | None = None
