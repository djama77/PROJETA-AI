from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Project, User
from ..domain_models import AuditEvent
from ..diagnostic_models import DiagnosticItem, ProjectStakeholder, ProjectNeed
from ..diagnostic_schemas import DiagnosticItemIn, StakeholderIn, NeedIn
from ..security import get_current_user, require_roles

router = APIRouter(tags=["Project diagnostic"])

def _project(db: Session, project_id: int, user: User):
    item = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return item

def _audit(db: Session, project_id: int, kind: str, item_id: int, action: str, user: User):
    db.add(AuditEvent(project_id=project_id, entity_type=kind, entity_id=item_id, action=action, actor=user.email))

@router.get("/projects/{project_id}/diagnostic")
def get_diagnostic(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _project(db, project_id, user)
    return {
        "items": list(db.scalars(select(DiagnosticItem).where(DiagnosticItem.project_id == project_id).order_by(DiagnosticItem.id)).all()),
        "stakeholders": list(db.scalars(select(ProjectStakeholder).where(ProjectStakeholder.project_id == project_id).order_by(ProjectStakeholder.id)).all()),
        "needs": list(db.scalars(select(ProjectNeed).where(ProjectNeed.project_id == project_id).order_by(ProjectNeed.id)).all()),
    }

@router.post("/diagnostic/items", status_code=201)
def create_diagnostic_item(payload: DiagnosticItemIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    _project(db, payload.project_id, user)
    item = DiagnosticItem(**payload.model_dump(), created_by_user_id=user.id)
    db.add(item); db.flush(); _audit(db, item.project_id, "diagnostic_item", item.id, "created", user); db.commit(); db.refresh(item)
    return item

@router.post("/diagnostic/stakeholders", status_code=201)
def create_stakeholder(payload: StakeholderIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    _project(db, payload.project_id, user)
    item = ProjectStakeholder(**payload.model_dump(), created_by_user_id=user.id)
    db.add(item); db.flush(); _audit(db, item.project_id, "stakeholder", item.id, "created", user); db.commit(); db.refresh(item)
    return item

@router.post("/diagnostic/needs", status_code=201)
def create_need(payload: NeedIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    _project(db, payload.project_id, user)
    item = ProjectNeed(**payload.model_dump(), created_by_user_id=user.id)
    db.add(item); db.flush(); _audit(db, item.project_id, "need", item.id, "created", user); db.commit(); db.refresh(item)
    return item
