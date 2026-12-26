from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, User
from ..domain_models import ProjectObjective, AuditEvent
from ..results_models import ProjectResult, LogframeEntry
from ..results_schemas import ResultInput, LogframeEntryInput
from ..security import get_current_user, require_roles

router = APIRouter(tags=["Results and logical framework"])


def ensure_project(db: Session, project_id: int, user: User):
    project = db.scalar(select(Project).where(
        Project.id == project_id,
        Project.organization_id == user.organization_id,
    ))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")


def ensure_objective(db: Session, objective_id: int, project_id: int):
    item = db.scalar(select(ProjectObjective).where(
        ProjectObjective.id == objective_id,
        ProjectObjective.project_id == project_id,
    ))
    if item is None:
        raise HTTPException(status_code=422, detail="L'objectif sélectionné n'appartient pas à ce projet.")


def ensure_result(db: Session, result_id: int, project_id: int):
    item = db.scalar(select(ProjectResult).where(
        ProjectResult.id == result_id,
        ProjectResult.project_id == project_id,
    ))
    if item is None:
        raise HTTPException(status_code=422, detail="Le résultat sélectionné n'appartient pas à ce projet.")
    return item


@router.get("/projects/{project_id}/results")
def list_results(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(ProjectResult).where(
        ProjectResult.project_id == project_id
    ).order_by(ProjectResult.id)).all())


@router.post("/projects/{project_id}/results", status_code=201)
def create_result(
    project_id: int,
    payload: ResultInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")),
    db: Session = Depends(get_db),
):
    ensure_project(db, project_id, user)
    if payload.objective_id is not None:
        ensure_objective(db, payload.objective_id, project_id)
    item = ProjectResult(project_id=project_id, **payload.model_dump())
    db.add(item)
    db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="result", entity_id=item.id,
                      action="created", actor=user.email, details="Résultat de projet créé."))
    db.commit()
    db.refresh(item)
    return item


@router.get("/projects/{project_id}/logframe")
def list_logframe(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(LogframeEntry).where(
        LogframeEntry.project_id == project_id
    ).order_by(LogframeEntry.id)).all())


@router.post("/projects/{project_id}/logframe", status_code=201)
def create_logframe_entry(
    project_id: int,
    payload: LogframeEntryInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")),
    db: Session = Depends(get_db),
):
    ensure_project(db, project_id, user)
    if payload.objective_id is not None:
        ensure_objective(db, payload.objective_id, project_id)
    result = ensure_result(db, payload.result_id, project_id) if payload.result_id is not None else None
    if result is not None and payload.objective_id is not None and result.objective_id not in (None, payload.objective_id):
        raise HTTPException(status_code=422, detail="Le résultat n'est pas rattaché à l'objectif sélectionné.")
    item = LogframeEntry(project_id=project_id, **payload.model_dump())
    db.add(item)
    db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="logframe_entry", entity_id=item.id,
                      action="created", actor=user.email, details="Ligne du cadre logique créée."))
    db.commit()
    db.refresh(item)
    return item
