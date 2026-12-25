from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, User
from ..domain_models import ProjectObjective, ProjectActivity, BudgetLine, ProjectIndicator, IndicatorObservation, ProjectRisk, AIProposal, AuditEvent
from ..domain_schemas import ObjectiveIn, ActivityIn, BudgetLineIn, IndicatorIn, ObservationIn, RiskIn, AIProposalIn, AIReviewIn
from ..security import get_current_user, require_roles

router = APIRouter(tags=["Project management"])

def ensure_project(db: Session, project_id: int, user: User):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")

def ensure_objective_in_project(db: Session, objective_id: int, project_id: int, user: User):
    ensure_project(db, project_id, user)
    objective = db.scalar(select(ProjectObjective).where(ProjectObjective.id == objective_id, ProjectObjective.project_id == project_id))
    if objective is None:
        raise HTTPException(status_code=404, detail="Objectif introuvable dans ce projet")
    return objective

def ensure_activity_in_project(db: Session, activity_id: int, project_id: int, user: User):
    ensure_project(db, project_id, user)
    activity = db.scalar(select(ProjectActivity).where(ProjectActivity.id == activity_id, ProjectActivity.project_id == project_id))
    if activity is None:
        raise HTTPException(status_code=404, detail="Activité introuvable dans ce projet")
    return activity

def record(db: Session, project_id: int, entity: str, entity_id: int, action: str, actor: str, details: str | None = None):
    db.add(AuditEvent(project_id=project_id, entity_type=entity, entity_id=entity_id, action=action, actor=actor, details=details))

@router.get("/projects/{project_id}/objectives")
def list_objectives(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(ProjectObjective).where(ProjectObjective.project_id == project_id).order_by(ProjectObjective.id)).all())

@router.post("/objectives", status_code=201)
def create_objective(payload: ObjectiveIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id, user)
    item = ProjectObjective(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "objective", item.id, "created", user.email); db.commit(); db.refresh(item)
    return item

@router.get("/projects/{project_id}/activities")
def list_activities(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(ProjectActivity).where(ProjectActivity.project_id == project_id).order_by(ProjectActivity.id)).all())

@router.post("/activities", status_code=201)
def create_activity(payload: ActivityIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id, user)
    if payload.objective_id is not None:
        ensure_objective_in_project(db, payload.objective_id, payload.project_id, user)
    item = ProjectActivity(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "activity", item.id, "created", user.email); db.commit(); db.refresh(item)
    return item

@router.get("/projects/{project_id}/budget")
def list_budget(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    items = list(db.scalars(select(BudgetLine).where(BudgetLine.project_id == project_id).order_by(BudgetLine.id)).all())
    return {"items": items, "total_by_currency": _budget_totals(items)}

def _budget_totals(items):
    totals = {}
    for item in items:
        totals[item.currency] = round(totals.get(item.currency, 0) + item.quantity * item.unit_cost, 2)
    return totals

@router.post("/budget-lines", status_code=201)
def create_budget_line(payload: BudgetLineIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id, user)
    if payload.activity_id is not None:
        ensure_activity_in_project(db, payload.activity_id, payload.project_id, user)
    item = BudgetLine(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "budget_line", item.id, "created", user.email); db.commit(); db.refresh(item)
    return {"id": item.id, "project_id": item.project_id, "label": item.label, "quantity": item.quantity, "unit_cost": item.unit_cost, "currency": item.currency, "amount": round(item.quantity * item.unit_cost, 2), "status": item.status}

@router.get("/projects/{project_id}/indicators")
def list_indicators(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(ProjectIndicator).where(ProjectIndicator.project_id == project_id).order_by(ProjectIndicator.id)).all())

@router.post("/indicators", status_code=201)
def create_indicator(payload: IndicatorIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id, user)
    item = ProjectIndicator(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "indicator", item.id, "created", user.email); db.commit(); db.refresh(item)
    return item

@router.post("/indicator-observations", status_code=201)
def create_observation(payload: ObservationIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    indicator = db.get(ProjectIndicator, payload.indicator_id)
    if indicator is None: raise HTTPException(404, "Indicateur introuvable")
    ensure_project(db, indicator.project_id, user)
    item = IndicatorObservation(indicator_id=payload.indicator_id, value=payload.value, observed_at=payload.observed_at, source_reference=payload.source_reference, entered_by=user.email)
    db.add(item); db.flush(); record(db, indicator.project_id, "indicator_observation", item.id, "created", user.email); db.commit(); db.refresh(item)
    return item

@router.get("/projects/{project_id}/risks")
def list_risks(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(ProjectRisk).where(ProjectRisk.project_id == project_id).order_by(ProjectRisk.id)).all())

@router.post("/risks", status_code=201)
def create_risk(payload: RiskIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id, user)
    item = ProjectRisk(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "risk", item.id, "created", user.email); db.commit(); db.refresh(item)
    return {**{c.name: getattr(item, c.name) for c in item.__table__.columns}, "criticality": item.probability * item.impact}

@router.post("/ai/proposals", status_code=201)
def create_ai_proposal(payload: AIProposalIn, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id, user)
    item = AIProposal(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "ai_proposal", item.id, "submitted_for_human_review", user.email); db.commit(); db.refresh(item)
    return item

@router.post("/ai/proposals/{proposal_id}/review")
def review_ai_proposal(proposal_id: int, payload: AIReviewIn, user: User = Depends(require_roles("admin", "reviewer")), db: Session = Depends(get_db)):
    item = db.get(AIProposal, proposal_id)
    if item is None: raise HTTPException(404, "Proposition IA introuvable")
    ensure_project(db, item.project_id, user)
    if item.status != "pending_review": raise HTTPException(409, "Cette proposition a déjà été examinée")
    item.status = payload.decision
    item.reviewed_by = user.email
    item.review_comment = payload.comment
    item.reviewed_at = datetime.now(timezone.utc)
    record(db, item.project_id, "ai_proposal", item.id, payload.decision, user.email, payload.comment)
    db.commit(); db.refresh(item)
    return item

@router.get("/projects/{project_id}/audit")
def list_audit(project_id: int, user: User = Depends(require_roles("admin", "project_manager", "reviewer")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(AuditEvent).where(AuditEvent.project_id == project_id).order_by(AuditEvent.created_at.desc())).all())
