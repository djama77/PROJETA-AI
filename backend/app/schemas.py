from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


STAGES = "idee|diagnostic|conception|planification|mise_en_oeuvre|suspendu|cloture|annule"


class ProjectCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=3, max_length=200)
    sector: str | None = Field(default=None, max_length=120)
    location: str | None = Field(default=None, max_length=200)
    description: str | None = None
    # Projects always enter the workflow as an idea; later stages require a transition.
    stage: str = Field(default="idee", pattern="^idee$")


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=3, max_length=200)
    sector: str | None = Field(default=None, max_length=120)
    location: str | None = Field(default=None, max_length=200)
    description: str | None = None
    expected_version: int | None = Field(default=None, ge=1)
    change_summary: str = Field(default="Mise à jour des informations du projet", min_length=3, max_length=500)


class ProjectTransitionIn(BaseModel):
    to_stage: str = Field(pattern=f"^({STAGES})$")
    reason: str = Field(min_length=10, max_length=1000)


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    reference_code: str
    version_number: int
    title: str
    sector: str | None
    location: str | None
    description: str | None
    stage: str
    created_at: datetime
    updated_at: datetime


class ProjectVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    project_id: int
    version_number: int
    snapshot: str
    change_summary: str
    created_by_user_id: int | None
    created_at: datetime


class ProjectLifecycleEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    project_id: int
    from_stage: str
    to_stage: str
    reason: str
    actor_user_id: int | None
    created_at: datetime
