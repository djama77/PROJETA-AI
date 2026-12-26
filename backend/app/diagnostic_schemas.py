from pydantic import BaseModel, ConfigDict, Field

class DiagnosticItemIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: int
    category: str = Field(pattern="^(context|problem|cause|effect|opportunity|constraint)$")
    title: str = Field(min_length=3, max_length=250)
    description: str | None = Field(default=None, max_length=10000)
    evidence: str | None = Field(default=None, max_length=10000)
    source_document: str | None = Field(default=None, max_length=500)
    source_locator: str | None = Field(default=None, max_length=120)

class StakeholderIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: int
    name: str = Field(min_length=2, max_length=200)
    stakeholder_type: str = Field(default="institution", max_length=80)
    interest: str | None = Field(default=None, max_length=5000)
    influence: int = Field(default=3, ge=1, le=5)
    expectations: str | None = Field(default=None, max_length=5000)
    contribution: str | None = Field(default=None, max_length=5000)
    position: str = Field(default="neutral", pattern="^(supportive|neutral|reserved|opposed)$")

class NeedIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: int
    target_group: str = Field(min_length=2, max_length=200)
    need: str = Field(min_length=3, max_length=300)
    justification: str | None = Field(default=None, max_length=10000)
    priority: int = Field(default=3, ge=1, le=5)
    evidence: str | None = Field(default=None, max_length=10000)
    source_document: str | None = Field(default=None, max_length=500)
    source_locator: str | None = Field(default=None, max_length=120)
