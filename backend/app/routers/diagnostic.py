from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, User
from ..diagnostic_models import ProjectDiagnostic, ProjectNeed, ProjectStakeholder
from ..diagnostic_schemas import DiagnosticWorkspaceInput
from ..domain_models import AuditEvent
from ..security import get_current_user, require_roles

router = APIRouter(tags=["Project diagnostic"])


def ensure_project(db: Session, project_id: int, user: User):
    project = db.scalar(select(Project).where(
        Project.id == project_id,
        Project.organization_id == user.organization_id,
    ))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return project


def workspace_read(db: Session, project_id: int):
    diagnostic = db.scalar(select(ProjectDiagnostic).where(ProjectDiagnostic.project_id == project_id))
    stakeholders = list(db.scalars(
        select(ProjectStakeholder).where(ProjectStakeholder.project_id == project_id).order_by(ProjectStakeholder.id)
    ).all())
    needs = list(db.scalars(
        select(ProjectNeed).where(ProjectNeed.project_id == project_id).order_by(ProjectNeed.priority.desc(), ProjectNeed.id)
    ).all())
    return {"diagnostic": diagnostic, "stakeholders": stakeholders, "needs": needs}


@router.get("/projects/{project_id}/diagnostic")
def read_diagnostic(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return workspace_read(db, project_id)


@router.put("/projects/{project_id}/diagnostic")
def save_diagnostic(
    project_id: int,
    payload: DiagnosticWorkspaceInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")),
    db: Session = Depends(get_db),
):
    ensure_project(db, project_id, user)
    diagnostic = db.scalar(select(ProjectDiagnostic).where(ProjectDiagnostic.project_id == project_id))
    values = payload.diagnostic.model_dump()
    if diagnostic is None:
        diagnostic = ProjectDiagnostic(project_id=project_id, **values)
        db.add(diagnostic)
        db.flush()
    else:
        for key, value in values.items():
            setattr(diagnostic, key, value)
        diagnostic.status = "draft"
        diagnostic.validated_by_user_id = None
        diagnostic.validated_at = None

    # The workspace is submitted as one snapshot; child records are replaced atomically.
    db.execute(delete(ProjectStakeholder).where(ProjectStakeholder.project_id == project_id))
    db.execute(delete(ProjectNeed).where(ProjectNeed.project_id == project_id))
    for item in payload.stakeholders:
        db.add(ProjectStakeholder(project_id=project_id, **item.model_dump()))
    for item in payload.needs:
        db.add(ProjectNeed(project_id=project_id, **item.model_dump()))

    db.add(AuditEvent(
        project_id=project_id,
        entity_type="diagnostic",
        entity_id=diagnostic.id,
        action="saved",
        actor=user.email,
        details="Espace diagnostic, besoins et parties prenantes enregistré.",
    ))
    db.commit()
    return workspace_read(db, project_id)


@router.post("/projects/{project_id}/diagnostic/validate")
def validate_diagnostic(
    project_id: int,
    user: User = Depends(require_roles("admin", "project_manager", "reviewer")),
    db: Session = Depends(get_db),
):
    ensure_project(db, project_id, user)
    diagnostic = db.scalar(select(ProjectDiagnostic).where(ProjectDiagnostic.project_id == project_id))
    if diagnostic is None:
        raise HTTPException(status_code=404, detail="Le diagnostic doit être enregistré avant validation.")
    if not (diagnostic.context_summary or "").strip() or not (diagnostic.problem_statement or "").strip():
        raise HTTPException(status_code=422, detail="Le contexte et la formulation du problème doivent être renseignés.")
    diagnostic.status = "validated"
    diagnostic.validated_by_user_id = user.id
    diagnostic.validated_at = datetime.now(timezone.utc)
    db.add(AuditEvent(
        project_id=project_id,
        entity_type="diagnostic",
        entity_id=diagnostic.id,
        action="validated",
        actor=user.email,
        details="Diagnostic validé par un utilisateur habilité.",
    ))
    db.commit()
    return workspace_read(db, project_id)
