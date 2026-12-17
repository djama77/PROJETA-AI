from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Project
from ..domain_models import ProjectObjective, ProjectActivity, BudgetLine, ProjectIndicator, IndicatorObservation, ProjectRisk, AIProposal, AuditEvent
from ..domain_schemas import ObjectiveIn, ActivityIn, BudgetLineIn, IndicatorIn, ObservationIn, RiskIn, AIProposalIn, AIReviewIn

router = APIRouter(tags=["Project management"])

def ensure_project(db: Session, project_id: int):
    if db.get(Project, project_id) is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")


def ensure_objective_in_project(db: Session, objective_id: int, project_id: int):
    objective = db.scalar(
        select(ProjectObjective).where(
            ProjectObjective.id == objective_id,
            ProjectObjective.project_id == project_id,
        )
    )
    if objective is None:
        raise HTTPException(status_code=404, detail="Objectif introuvable dans ce projet")
    return objective


def ensure_activity_in_project(db: Session, activity_id: int, project_id: int):
    activity = db.scalar(
        select(ProjectActivity).where(
            ProjectActivity.id == activity_id,
            ProjectActivity.project_id == project_id,
        )
    )
    if activity is None:
        raise HTTPException(status_code=404, detail="Activité introuvable dans ce projet")
    return activity

def record(db: Session, project_id: int, entity: str, entity_id: int, action: str, actor: str = "system", details: str | None = None):
    db.add(AuditEvent(project_id=project_id, entity_type=entity, entity_id=entity_id, action=action, actor=actor, details=details))

@router.get("/projects/{project_id}/objectives")
def list_objectives(project_id: int, db: Session = Depends(get_db)):
    ensure_project(db, project_id)
    return list(db.scalars(select(ProjectObjective).where(ProjectObjective.project_id == project_id).order_by(ProjectObjective.id)).all())

@router.post("/objectives", status_code=201)
def create_objective(payload: ObjectiveIn, db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id)
    item = ProjectObjective(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "objective", item.id, "created"); db.commit(); db.refresh(item)
    return item

@router.get("/projects/{project_id}/activities")
def list_activities(project_id: int, db: Session = Depends(get_db)):
    ensure_project(db, project_id)
    return list(db.scalars(select(ProjectActivity).where(ProjectActivity.project_id == project_id).order_by(ProjectActivity.id)).all())

@router.post("/activities", status_code=201)
def create_activity(payload: ActivityIn, db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id)
    if payload.objective_id is not None:
        ensure_objective_in_project(db, payload.objective_id, payload.project_id)
    item = ProjectActivity(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "activity", item.id, "created"); db.commit(); db.refresh(item)
    return item

@router.get("/projects/{project_id}/budget")
def list_budget(project_id: int, db: Session = Depends(get_db)):
    ensure_project(db, project_id)
    items = list(db.scalars(select(BudgetLine).where(BudgetLine.project_id == project_id).order_by(BudgetLine.id)).all())
    return {"items": items, "total_by_currency": _budget_totals(items)}

def _budget_totals(items):
    totals = {}
    for item in items:
        totals[item.currency] = round(totals.get(item.currency, 0) + item.quantity * item.unit_cost, 2)
    return totals

@router.post("/budget-lines", status_code=201)
def create_budget_line(payload: BudgetLineIn, db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id)
    if payload.activity_id is not None:
        ensure_activity_in_project(db, payload.activity_id, payload.project_id)
    item = BudgetLine(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "budget_line", item.id, "created"); db.commit(); db.refresh(item)
    return { "id": item.id, "project_id": item.project_id, "label": item.label, "quantity": item.quantity, "unit_cost": item.unit_cost, "currency": item.currency, "amount": round(item.quantity * item.unit_cost, 2), "status": item.status }

@router.get("/projects/{project_id}/indicators")
def list_indicators(project_id: int, db: Session = Depends(get_db)):
    ensure_project(db, project_id)
    return list(db.scalars(select(ProjectIndicator).where(ProjectIndicator.project_id == project_id).order_by(ProjectIndicator.id)).all())

@router.post("/indicators", status_code=201)
def create_indicator(payload: IndicatorIn, db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id)
    item = ProjectIndicator(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "indicator", item.id, "created"); db.commit(); db.refresh(item)
    return item

@router.post("/indicator-observations", status_code=201)
def create_observation(payload: ObservationIn, db: Session = Depends(get_db)):
    indicator = db.get(ProjectIndicator, payload.indicator_id)
    if indicator is None: raise HTTPException(404, "Indicateur introuvable")
    item = IndicatorObservation(**payload.model_dump())
    db.add(item); db.flush(); record(db, indicator.project_id, "indicator_observation", item.id, "created", payload.entered_by or "unknown"); db.commit(); db.refresh(item)
    return item

@router.get("/projects/{project_id}/risks")
def list_risks(project_id: int, db: Session = Depends(get_db)):
    ensure_project(db, project_id)
    return list(db.scalars(select(ProjectRisk).where(ProjectRisk.project_id == project_id).order_by(ProjectRisk.id)).all())

@router.post("/risks", status_code=201)
def create_risk(payload: RiskIn, db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id)
    item = ProjectRisk(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "risk", item.id, "created"); db.commit(); db.refresh(item)
    return {**{c.name: getattr(item, c.name) for c in item.__table__.columns}, "criticality": item.probability * item.impact}

@router.post("/ai/proposals", status_code=201)
def create_ai_proposal(payload: AIProposalIn, db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id)
    item = AIProposal(**payload.model_dump())
    db.add(item); db.flush(); record(db, item.project_id, "ai_proposal", item.id, "submitted_for_human_review"); db.commit(); db.refresh(item)
    return item

@router.post("/ai/proposals/{proposal_id}/review")
def review_ai_proposal(proposal_id: int, payload: AIReviewIn, db: Session = Depends(get_db)):
    item = db.get(AIProposal, proposal_id)
    if item is None: raise HTTPException(404, "Proposition IA introuvable")
    if item.status != "pending_review": raise HTTPException(409, "Cette proposition a déjà été examinée")
    item.status = payload.decision
    item.reviewed_by = payload.reviewer
    item.review_comment = payload.comment
    item.reviewed_at = datetime.now(timezone.utc)
    record(db, item.project_id, "ai_proposal", item.id, payload.decision, payload.reviewer, payload.comment)
    db.commit(); db.refresh(item)
    return item

@router.get("/projects/{project_id}/audit")
def list_audit(project_id: int, db: Session = Depends(get_db)):
    ensure_project(db, project_id)
    return list(db.scalars(select(AuditEvent).where(
        AuditEvent.project_id == project_id
    ).order_by(AuditEvent.created_at.desc())).all())
