from pydantic import BaseModel, ConfigDict, Field


class DiagnosticFields(BaseModel):
    model_config = ConfigDict(extra="forbid")

    context_summary: str | None = Field(default=None, max_length=12000)
    territorial_context: str | None = Field(default=None, max_length=12000)
    institutional_context: str | None = Field(default=None, max_length=12000)
    problem_statement: str | None = Field(default=None, max_length=12000)
    problem_causes: str | None = Field(default=None, max_length=12000)
    problem_effects: str | None = Field(default=None, max_length=12000)
    target_groups: str | None = Field(default=None, max_length=8000)
    opportunities: str | None = Field(default=None, max_length=12000)
    constraints: str | None = Field(default=None, max_length=12000)
    strengths: str | None = Field(default=None, max_length=8000)
    weaknesses: str | None = Field(default=None, max_length=8000)
    swot_opportunities: str | None = Field(default=None, max_length=8000)
    threats: str | None = Field(default=None, max_length=8000)
    evidence_notes: str | None = Field(default=None, max_length=12000)


class StakeholderInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=2, max_length=200)
    category: str | None = Field(default=None, max_length=100)
    interest_level: int = Field(default=3, ge=1, le=5)
    influence_level: int = Field(default=3, ge=1, le=5)
    position: str = Field(default="unknown", pattern="^(supportive|neutral|resistant|unknown)$")
    expectations: str | None = Field(default=None, max_length=4000)
    contribution: str | None = Field(default=None, max_length=4000)
    engagement_strategy: str | None = Field(default=None, max_length=4000)


class NeedInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=3, max_length=250)
    description: str | None = Field(default=None, max_length=6000)
    target_group: str | None = Field(default=None, max_length=200)
    priority: int = Field(default=3, ge=1, le=5)
    evidence: str | None = Field(default=None, max_length=4000)


class DiagnosticWorkspaceInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    diagnostic: DiagnosticFields
    stakeholders: list[StakeholderInput] = Field(default_factory=list, max_length=100)
    needs: list[NeedInput] = Field(default_factory=list, max_length=100)
