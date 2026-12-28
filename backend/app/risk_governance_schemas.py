from datetime import date
from pydantic import BaseModel, ConfigDict, Field, model_validator


class RiskInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=2, max_length=40)
    category: str = Field(default="other", pattern="^(strategic|operational|financial|technical|environmental|social|institutional|other)$")
    title: str = Field(min_length=3, max_length=300)
    description: str = Field(min_length=5, max_length=5000)
    causes: str | None = Field(default=None, max_length=5000)
    consequences: str = Field(min_length=3, max_length=5000)
    probability: int = Field(ge=1, le=5)
    impact: int = Field(ge=1, le=5)
    mitigation: str = Field(min_length=5, max_length=5000)
    contingency: str | None = Field(default=None, max_length=5000)
    owner: str = Field(min_length=2, max_length=200)
    review_date: date | None = None


class RiskReviewInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    residual_probability: int = Field(ge=1, le=5)
    residual_impact: int = Field(ge=1, le=5)
    status: str = Field(pattern="^(open|mitigating|accepted|closed)$")
    comment: str = Field(min_length=5, max_length=4000)


class ResponsibilityInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entity_type: str = Field(pattern="^(task|activity)$")
    entity_id: int = Field(gt=0)
    responsibility_role: str = Field(pattern="^(R|A|C|I)$")
    responsible_party: str = Field(min_length=2, max_length=200)
    notes: str | None = Field(default=None, max_length=3000)


class GovernanceDecisionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision_date: date
    subject: str = Field(min_length=3, max_length=300)
    decision: str = Field(min_length=5, max_length=8000)
    authority: str = Field(min_length=2, max_length=200)
    reference: str | None = Field(default=None, max_length=200)


class DecisionValidationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: str = Field(pattern="^(validated|rejected)$")
    comment: str = Field(min_length=5, max_length=4000)
