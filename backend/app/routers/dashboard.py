from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Project, User
from ..domain_models import ProjectActivity, BudgetLine, ProjectIndicator, ProjectRisk
from ..security import get_current_user

router = APIRouter(tags=["Dashboards"])

@router.get("/projects/{project_id}/dashboard")
def project_dashboard(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if project is None:
        raise HTTPException(404, "Projet introuvable")
    activities = list(db.scalars(select(ProjectActivity).where(ProjectActivity.project_id == project_id)).all())
    lines = list(db.scalars(select(BudgetLine).where(BudgetLine.project_id == project_id)).all())
    indicators = db.scalar(select(func.count(ProjectIndicator.id)).where(ProjectIndicator.project_id == project_id)) or 0
    risks = list(db.scalars(select(ProjectRisk).where(ProjectRisk.project_id == project_id)).all())
    by_currency = {}
    for line in lines:
        by_currency[line.currency] = round(by_currency.get(line.currency, 0) + line.quantity * line.unit_cost, 2)
    progress = round(sum(a.progress for a in activities) / len(activities), 1) if activities else 0
    return {
        "project_id": project_id, "project_title": project.title,
        "activities": {"total": len(activities), "completed": sum(a.status == "completed" for a in activities), "average_progress": progress},
        "budget_estimates_by_currency": by_currency, "indicators_count": indicators,
        "risks": {"total": len(risks), "critical": sum(r.probability * r.impact >= 15 for r in risks)},
        "notice": "Indicateurs calculés à partir des enregistrements disponibles ; aucun avancement ou dépense réelle n'est supposé."
    }
