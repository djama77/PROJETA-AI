import json
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..domain_models import AuditEvent
from ..models import Project, ProjectLifecycleEvent, ProjectVersion, User
from ..schemas import (
    ProjectCreate, ProjectLifecycleEventRead, ProjectRead, ProjectTransitionIn,
    ProjectUpdate, ProjectVersionRead,
)
from ..security import get_current_user, require_roles

router = APIRouter(prefix="/projects", tags=["Projects"])

ALLOWED_TRANSITIONS = {
    "idee": {"diagnostic", "annule"},
    "diagnostic": {"idee", "conception", "suspendu", "annule"},
    "conception": {"diagnostic", "planification", "suspendu", "annule"},
    "planification": {"conception", "mise_en_oeuvre", "suspendu", "annule"},
    "mise_en_oeuvre": {"planification", "suspendu", "cloture"},
    "suspendu": {"diagnostic", "conception", "planification", "mise_en_oeuvre", "annule"},
    "cloture": set(),
    "annule": set(),
}


def _get_project(db: Session, project_id: int, user: User) -> Project:
    project = db.scalar(
        select(Project).where(
            Project.id == project_id,
            Project.organization_id == user.organization_id,
        )
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return project


def _snapshot(project: Project) -> str:
    values = {
        "id": project.id,
        "reference_code": project.reference_code,
        "version_number": project.version_number,
        "title": project.title,
        "sector": project.sector,
        "location": project.location,
        "description": project.description,
        "stage": project.stage,
        "organization_id": project.organization_id,
    }
    return json.dumps(values, ensure_ascii=False, sort_keys=True)


def _save_version(db: Session, project: Project, user: User, summary: str) -> None:
    db.add(ProjectVersion(
        project_id=project.id,
        version_number=project.version_number,
        snapshot=_snapshot(project),
        change_summary=summary,
        created_by_user_id=user.id,
    ))
    db.add(AuditEvent(
        project_id=project.id,
        entity_type="project",
        entity_id=project.id,
        action="version_created",
        actor=user.email,
        details=summary,
    ))


@router.get("/portfolio")
def get_portfolio(
    q: str | None = Query(default=None, max_length=200),
    stage: str | None = Query(default=None, max_length=40),
    sector: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = select(Project).where(Project.organization_id == user.organization_id)
    if q:
        statement = statement.where(Project.title.ilike(f"%{q.strip()}%"))
    if stage:
        statement = statement.where(Project.stage == stage)
    if sector:
        statement = statement.where(Project.sector == sector)
    all_projects = list(db.scalars(statement.order_by(Project.updated_at.desc())).all())
    total = len(all_projects)
    counts: dict[str, int] = {}
    for project in all_projects:
        counts[project.stage] = counts.get(project.stage, 0) + 1
    return {
        "items": all_projects[offset:offset + limit],
        "total": total,
        "limit": limit,
        "offset": offset,
        "counts_by_stage": counts,
    }


@router.get("", response_model=list[ProjectRead])
def list_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list(
        db.scalars(
            select(Project)
            .where(Project.organization_id == user.organization_id)
            .order_by(Project.updated_at.desc())
        ).all()
    )


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    user: User = Depends(require_roles("admin", "project_manager", "editor")),
    db: Session = Depends(get_db),
):
    project = Project(
        **payload.model_dump(),
        organization_id=user.organization_id,
        created_by_user_id=user.id,
    )
    db.add(project)
    db.flush()
    project.version_number = 1
    _save_version(db, project, user, "Création du projet")
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}/versions", response_model=list[ProjectVersionRead])
def list_project_versions(
    project_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_project(db, project_id, user)
    return list(
        db.scalars(
            select(ProjectVersion)
            .where(ProjectVersion.project_id == project_id)
            .order_by(ProjectVersion.version_number.desc())
        ).all()
    )


@router.get("/{project_id}/lifecycle", response_model=list[ProjectLifecycleEventRead])
def list_project_lifecycle(
    project_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_project(db, project_id, user)
    return list(
        db.scalars(
            select(ProjectLifecycleEvent)
            .where(ProjectLifecycleEvent.project_id == project_id)
            .order_by(ProjectLifecycleEvent.created_at.desc())
        ).all()
    )


@router.post("/{project_id}/transition", response_model=ProjectRead)
def transition_project(
    project_id: int,
    payload: ProjectTransitionIn,
    user: User = Depends(require_roles("admin", "project_manager")),
    db: Session = Depends(get_db),
):
    project = _get_project(db, project_id, user)
    if payload.to_stage not in ALLOWED_TRANSITIONS.get(project.stage, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Transition interdite : {project.stage} vers {payload.to_stage}.",
        )
    previous_stage = project.stage
    project.stage = payload.to_stage
    project.version_number += 1
    db.add(ProjectLifecycleEvent(
        project_id=project.id,
        from_stage=previous_stage,
        to_stage=payload.to_stage,
        reason=payload.reason,
        actor_user_id=user.id,
    ))
    _save_version(db, project, user, f"Changement d'étape : {previous_stage} → {payload.to_stage}")
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _get_project(db, project_id, user)


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    user: User = Depends(require_roles("admin", "project_manager", "editor")),
    db: Session = Depends(get_db),
):
    project = _get_project(db, project_id, user)
    if payload.expected_version is not None and payload.expected_version != project.version_number:
        raise HTTPException(status_code=409, detail="Le projet a été modifié par un autre utilisateur. Rechargez la fiche.")
    changes = payload.model_dump(exclude_unset=True, exclude={"expected_version", "change_summary"})
    if not changes:
        return project
    for field, value in changes.items():
        setattr(project, field, value)
    project.version_number += 1
    db.flush()
    _save_version(db, project, user, payload.change_summary)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    user: User = Depends(require_roles("admin", "project_manager")),
    db: Session = Depends(get_db),
):
    project = _get_project(db, project_id, user)
    if project.stage != "idee":
        raise HTTPException(
            status_code=409,
            detail="Un projet ayant dépassé l'étape Idée ne peut pas être supprimé physiquement.",
        )
    db.delete(project)
    db.commit()
    return None
