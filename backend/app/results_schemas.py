from pydantic import BaseModel, ConfigDict, Field


class ResultInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    objective_id: int | None = None
    level: str = Field(default="output", pattern="^(impact|outcome|output)$")
    title: str = Field(min_length=3, max_length=300)
    description: str | None = Field(default=None, max_length=8000)
    verification_notes: str | None = Field(default=None, max_length=4000)


class LogframeEntryInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    objective_id: int | None = None
    result_id: int | None = None
    level: str = Field(pattern="^(impact|outcome|output|activity)$")
    narrative: str = Field(min_length=5, max_length=6000)
    indicators: str | None = Field(default=None, max_length=4000)
    means_of_verification: str | None = Field(default=None, max_length=4000)
    assumptions: str | None = Field(default=None, max_length=4000)
    risks: str | None = Field(default=None, max_length=4000)
