from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    sector: str | None = Field(default=None, max_length=120)
    location: str | None = Field(default=None, max_length=200)
    description: str | None = None
    stage: str = Field(default="idee", pattern="^(idee|diagnostic|conception|planification|mise_en_oeuvre|cloture)$")


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    sector: str | None = Field(default=None, max_length=120)
    location: str | None = Field(default=None, max_length=200)
    description: str | None = None
    stage: str | None = Field(default=None, pattern="^(idee|diagnostic|conception|planification|mise_en_oeuvre|cloture)$")


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    sector: str | None
    location: str | None
    description: str | None
    stage: str
    created_at: datetime
    updated_at: datetime
