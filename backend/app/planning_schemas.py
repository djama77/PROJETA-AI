from datetime import date
from pydantic import BaseModel, ConfigDict, Field, model_validator


class TaskInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    parent_task_id: int | None = None
    code: str | None = Field(default=None, max_length=40)
    title: str = Field(min_length=3, max_length=300)
    description: str | None = Field(default=None, max_length=8000)
    responsible: str | None = Field(default=None, max_length=200)
    start_date: str | None = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    end_date: str | None = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    duration_days: int | None = Field(default=None, ge=1, le=3650)
    progress: int = Field(default=0, ge=0, le=100)
    status: str = Field(default="planned", pattern="^(planned|in_progress|completed|blocked|cancelled)$")
    sort_order: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date:
            if date.fromisoformat(self.end_date) < date.fromisoformat(self.start_date):
                raise ValueError("La date de fin doit être postérieure ou égale à la date de début.")
        return self


class DependencyInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    predecessor_task_id: int
    successor_task_id: int
    dependency_type: str = Field(default="FS", pattern="^(FS|SS|FF|SF)$")
    lag_days: int = Field(default=0, ge=-365, le=365)
