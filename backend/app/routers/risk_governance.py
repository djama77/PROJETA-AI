from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, User
from ..domain_models import ProjectActivity, AuditEvent
from ..planning_models import ProjectTask
from ..risk_governance_models import (
    ProjectRiskRegisterItem, ProjectRiskReview, ProjectResponsibilityAssignment, ProjectGovernanceDecision
)
from ..risk_governance_schemas import (
    RiskInput, RiskReviewInput, ResponsibilityInput, GovernanceDecisionInput, DecisionValidationInput
)
from ..security import get_current_user, require_roles

router = APIRouter(tags=["Risk and governance"])


def ensure_project(db: Session, project_id: int, user: User):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return project


def risk_level(probability: int, impact: int) -> str:
    score = probability * impact
    if score <= 4:
        return "faible"
    if score <= 9:
        return "modere"
    if score <= 16:
        return "eleve"
    return "critique"


def risk_view(item: ProjectRiskRegisterItem):
    reviews = []
    return {
        "id": item.id, "project_id": item.project_id, "code": item.code, "category": item.category,
        "title": item.title, "description": item.description, "causes": item.causes,
        "consequences": item.consequences, "probability": item.probability, "impact": item.impact,
        "inherent_score": item.probability * item.impact,
        "inherent_level": risk_level(item.probability, item.impact),
        "residual_probability": item.residual_probability, "residual_impact": item.residual_impact,
        "residual_score": item.residual_probability * item.residual_impact,
        "residual_level": risk_level(item.residual_probability, item.residual_impact),
        "mitigation": item.mitigation, "contingency": item.contingency, "owner": item.owner,
        "review_date": item.review_date.isoformat() if item.review_date else None,
        "status": item.status, "created_at": item.created_at.isoformat(),
        "updated_at": item.updated_at.isoformat(),
    }


def decision_view(item: ProjectGovernanceDecision):
    return {
        "id": item.id, "project_id": item.project_id, "decision_date": item.decision_date.isoformat(),
        "subject": item.subject, "decision": item.decision, "authority": item.authority,
        "reference": item.reference, "status": item.status, "validation_comment": item.validation_comment,
        "validated_at": item.validated_at.isoformat() if item.validated_at else None,
        "created_at": item.created_at.isoformat(),
    }


@router.get("/projects/{project_id}/governance")
def read_governance(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    risks = list(db.scalars(select(ProjectRiskRegisterItem).where(
        ProjectRiskRegisterItem.project_id == project_id
    ).order_by(ProjectRiskRegisterItem.id)).all())
    assignments = list(db.scalars(select(ProjectResponsibilityAssignment).where(
        ProjectResponsibilityAssignment.project_id == project_id
    ).order_by(ProjectResponsibilityAssignment.entity_type, ProjectResponsibilityAssignment.entity_id,
               ProjectResponsibilityAssignment.responsibility_role, ProjectResponsibilityAssignment.id)).all())
    decisions = list(db.scalars(select(ProjectGovernanceDecision).where(
        ProjectGovernanceDecision.project_id == project_id
    ).order_by(ProjectGovernanceDecision.decision_date.desc(), ProjectGovernanceDecision.id.desc())).all())
    return {
        "risks": [risk_view(item) for item in risks],
        "responsibilities": [{
            "id": item.id, "entity_type": item.entity_type, "entity_id": item.entity_id,
            "responsibility_role": item.responsibility_role, "responsible_party": item.responsible_party,
            "notes": item.notes, "created_at": item.created_at.isoformat()
        } for item in assignments],
        "decisions": [decision_view(item) for item in decisions],
        "summary": {
            "risks_total": len(risks),
            "risks_critical": sum(1 for item in risks if risk_level(item.residual_probability, item.residual_impact) == "critique" and item.status != "closed"),
            "risks_open": sum(1 for item in risks if item.status in ("open", "mitigating")),
            "decisions_pending": sum(1 for item in decisions if item.status == "draft"),
            "decisions_validated": sum(1 for item in decisions if item.status == "validated"),
            "responsibility_assignments": len(assignments),
        }
    }


@router.post("/projects/{project_id}/governance/risks", status_code=201)
def create_risk(project_id: int, payload: RiskInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    if db.scalar(select(ProjectRiskRegisterItem).where(
        ProjectRiskRegisterItem.project_id == project_id, ProjectRiskRegisterItem.code == payload.code
    )) is not None:
        raise HTTPException(status_code=409, detail="Ce code de risque existe déjà pour ce projet.")
    item = ProjectRiskRegisterItem(
        project_id=project_id, created_by_user_id=user.id,
        residual_probability=payload.probability, residual_impact=payload.impact,
        **payload.model_dump()
    )
    db.add(item); db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="project_risk", entity_id=item.id,
        action="created", actor=user.email, details="Risque enregistré ; cotation résiduelle initialisée au niveau inhérent."))
    db.commit(); db.refresh(item)
    return risk_view(item)


@router.post("/projects/{project_id}/governance/risks/{risk_id}/review")
def review_risk(project_id: int, risk_id: int, payload: RiskReviewInput,
    user: User = Depends(require_roles("admin", "project_manager", "reviewer")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    item = db.scalar(select(ProjectRiskRegisterItem).where(
        ProjectRiskRegisterItem.id == risk_id, ProjectRiskRegisterItem.project_id == project_id
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Risque introuvable")
    previous = item.status
    item.residual_probability = payload.residual_probability
    item.residual_impact = payload.residual_impact
    item.status = payload.status
    db.add(ProjectRiskReview(
        risk_id=item.id, previous_status=previous, new_status=payload.status,
        residual_probability=payload.residual_probability, residual_impact=payload.residual_impact,
        comment=payload.comment, reviewed_by_user_id=user.id
    ))
    db.add(AuditEvent(project_id=project_id, entity_type="project_risk", entity_id=item.id,
        action="reviewed", actor=user.email, details=payload.comment))
    db.commit(); db.refresh(item)
    return risk_view(item)


@router.post("/projects/{project_id}/governance/responsibilities", status_code=201)
def create_responsibility(project_id: int, payload: ResponsibilityInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    if payload.entity_type == "task":
        entity = db.scalar(select(ProjectTask).where(ProjectTask.id == payload.entity_id, ProjectTask.project_id == project_id))
    else:
        entity = db.scalar(select(ProjectActivity).where(ProjectActivity.id == payload.entity_id, ProjectActivity.project_id == project_id))
    if entity is None:
        raise HTTPException(status_code=422, detail="L'activité ou la tâche sélectionnée n'appartient pas à ce projet.")
    if payload.responsibility_role == "A" and db.scalar(select(ProjectResponsibilityAssignment).where(
        ProjectResponsibilityAssignment.project_id == project_id,
        ProjectResponsibilityAssignment.entity_type == payload.entity_type,
        ProjectResponsibilityAssignment.entity_id == payload.entity_id,
        ProjectResponsibilityAssignment.responsibility_role == "A"
    )) is not None:
        raise HTTPException(status_code=409, detail="Une seule partie redevable (A) peut être désignée pour cette activité ou tâche.")
    duplicate = db.scalar(select(ProjectResponsibilityAssignment).where(
        ProjectResponsibilityAssignment.project_id == project_id,
        ProjectResponsibilityAssignment.entity_type == payload.entity_type,
        ProjectResponsibilityAssignment.entity_id == payload.entity_id,
        ProjectResponsibilityAssignment.responsibility_role == payload.responsibility_role,
        ProjectResponsibilityAssignment.responsible_party == payload.responsible_party
    ))
    if duplicate is not None:
        raise HTTPException(status_code=409, detail="Cette affectation RACI existe déjà.")
    item = ProjectResponsibilityAssignment(project_id=project_id, created_by_user_id=user.id, **payload.model_dump())
    db.add(item); db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="raci_assignment", entity_id=item.id,
        action="created", actor=user.email, details=f"{payload.responsibility_role} — {payload.responsible_party}"))
    db.commit(); db.refresh(item)
    return {"id": item.id, "entity_type": item.entity_type, "entity_id": item.entity_id,
        "responsibility_role": item.responsibility_role, "responsible_party": item.responsible_party,
        "notes": item.notes}


@router.post("/projects/{project_id}/governance/decisions", status_code=201)
def create_decision(project_id: int, payload: GovernanceDecisionInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    item = ProjectGovernanceDecision(project_id=project_id, created_by_user_id=user.id, **payload.model_dump())
    db.add(item); db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="governance_decision", entity_id=item.id,
        action="created", actor=user.email, details="Décision inscrite au registre en attente de validation."))
    db.commit(); db.refresh(item)
    return decision_view(item)


@router.post("/projects/{project_id}/governance/decisions/{decision_id}/validate")
def validate_decision(project_id: int, decision_id: int, payload: DecisionValidationInput,
    user: User = Depends(require_roles("admin", "reviewer")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    item = db.scalar(select(ProjectGovernanceDecision).where(
        ProjectGovernanceDecision.id == decision_id, ProjectGovernanceDecision.project_id == project_id
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Décision introuvable")
    if item.status != "draft":
        raise HTTPException(status_code=409, detail="Cette décision a déjà été examinée.")
    item.status = payload.decision
    item.validation_comment = payload.comment
    item.validated_by_user_id = user.id
    item.validated_at = datetime.now(timezone.utc)
    db.add(AuditEvent(project_id=project_id, entity_type="governance_decision", entity_id=item.id,
        action=payload.decision, actor=user.email, details=payload.comment))
    db.commit(); db.refresh(item)
    return decision_view(item)
