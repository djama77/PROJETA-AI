from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, User
from ..domain_models import ProjectActivity, AuditEvent
from ..budget_models import ProjectBudgetLine, ProjectFundingSource, ProjectExpenditure
from ..budget_schemas import BudgetLineInput, FundingSourceInput, ExpenditureInput, ExpenditureReviewInput
from ..security import get_current_user, require_roles

router = APIRouter(tags=["Budget and financing"])
CENT = Decimal("0.01")


def ensure_project(db: Session, project_id: int, user: User):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return project


def money(value: Decimal) -> str:
    return str(Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP))


def ensure_related(db: Session, model, item_id: int | None, project_id: int, label: str):
    if item_id is None:
        return None
    item = db.scalar(select(model).where(model.id == item_id, model.project_id == project_id))
    if item is None:
        raise HTTPException(status_code=422, detail=f"{label} sélectionné n'appartient pas à ce projet.")
    return item


def record(db: Session, project_id: int, entity_type: str, entity_id: int, action: str, actor: str, details: str | None = None):
    db.add(AuditEvent(project_id=project_id, entity_type=entity_type, entity_id=entity_id, action=action, actor=actor, details=details))


def line_view(item: ProjectBudgetLine):
    amount = (item.quantity * item.unit_cost).quantize(CENT, rounding=ROUND_HALF_UP)
    return {
        "id": item.id, "project_id": item.project_id, "activity_id": item.activity_id,
        "code": item.code, "category": item.category, "label": item.label,
        "quantity": str(item.quantity), "unit": item.unit, "unit_cost": money(item.unit_cost),
        "currency": item.currency, "amount": money(amount), "period": item.period,
        "funding_source": item.funding_source, "assumption": item.assumption,
        "justification": item.justification, "status": item.status, "created_at": item.created_at,
    }


def funding_view(item: ProjectFundingSource):
    return {
        "id": item.id, "project_id": item.project_id, "name": item.name, "source_type": item.source_type,
        "currency": item.currency, "expected_amount": money(item.expected_amount),
        "secured_amount": money(item.secured_amount), "status": item.status,
        "reference": item.reference, "notes": item.notes, "created_at": item.created_at,
    }


def expenditure_view(item: ProjectExpenditure):
    return {
        "id": item.id, "project_id": item.project_id, "budget_line_id": item.budget_line_id,
        "funding_source_id": item.funding_source_id, "reference": item.reference, "label": item.label,
        "expenditure_date": item.expenditure_date, "amount": money(item.amount), "currency": item.currency,
        "evidence_reference": item.evidence_reference, "verification_status": item.verification_status,
        "created_at": item.created_at, "verified_at": item.verified_at,
    }


@router.get("/projects/{project_id}/budget")
def read_budget(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    lines = list(db.scalars(select(ProjectBudgetLine).where(ProjectBudgetLine.project_id == project_id).order_by(ProjectBudgetLine.id)).all())
    sources = list(db.scalars(select(ProjectFundingSource).where(ProjectFundingSource.project_id == project_id).order_by(ProjectFundingSource.id)).all())
    expenditures = list(db.scalars(select(ProjectExpenditure).where(ProjectExpenditure.project_id == project_id).order_by(ProjectExpenditure.expenditure_date, ProjectExpenditure.id)).all())
    totals: dict[str, dict[str, Decimal]] = {}
    for line in lines:
        row = totals.setdefault(line.currency, {
            "planned": Decimal("0"), "spent_verified": Decimal("0"),
            "spent_unverified": Decimal("0"), "spent_rejected": Decimal("0")
        })
        row["planned"] += line.quantity * line.unit_cost
    for expense in expenditures:
        row = totals.setdefault(expense.currency, {
            "planned": Decimal("0"), "spent_verified": Decimal("0"),
            "spent_unverified": Decimal("0"), "spent_rejected": Decimal("0")
        })
        if expense.verification_status == "verified":
            row["spent_verified"] += expense.amount
        elif expense.verification_status == "rejected":
            row["spent_rejected"] += expense.amount
        else:
            row["spent_unverified"] += expense.amount
    budget_variance = {}
    for currency, values in totals.items():
        variance = values["planned"] - values["spent_verified"]
        execution_rate = (values["spent_verified"] / values["planned"] * Decimal("100")) if values["planned"] > 0 else None
        budget_variance[currency] = {
            "planned": money(values["planned"]),
            "spent_verified": money(values["spent_verified"]),
            "spent_unverified": money(values["spent_unverified"]),
            "spent_rejected": money(values["spent_rejected"]),
            "remaining_vs_verified_spend": money(variance),
            "execution_rate_percent": money(execution_rate) if execution_rate is not None else None,
        }
    return {
        "lines": [line_view(item) for item in lines],
        "funding_sources": [funding_view(item) for item in sources],
        "expenditures": [expenditure_view(item) for item in expenditures],
        "totals_by_currency": {
            currency: {key: money(value) for key, value in values.items()}
            for currency, values in totals.items()
        },
        "budget_variance_by_currency": budget_variance,
    }


@router.post("/projects/{project_id}/budget/lines", status_code=201)
def create_budget_line(project_id: int, payload: BudgetLineInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    ensure_related(db, ProjectActivity, payload.activity_id, project_id, "L'activité")
    item = ProjectBudgetLine(project_id=project_id, **payload.model_dump())
    db.add(item); db.flush()
    record(db, project_id, "budget_line", item.id, "created", user.email, "Ligne budgétaire créée en brouillon.")
    db.commit(); db.refresh(item)
    return line_view(item)


@router.post("/projects/{project_id}/budget/funding-sources", status_code=201)
def create_funding_source(project_id: int, payload: FundingSourceInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    if payload.secured_amount > payload.expected_amount:
        raise HTTPException(status_code=422, detail="Le financement acquis ne peut dépasser le montant attendu.")
    item = ProjectFundingSource(project_id=project_id, **payload.model_dump())
    item.status = "secured" if item.secured_amount == item.expected_amount and item.expected_amount > 0 else ("partial" if item.secured_amount > 0 else "expected")
    db.add(item); db.flush()
    record(db, project_id, "funding_source", item.id, "created", user.email, "Source de financement enregistrée.")
    db.commit(); db.refresh(item)
    return funding_view(item)


@router.post("/projects/{project_id}/budget/expenditures", status_code=201)
def create_expenditure(project_id: int, payload: ExpenditureInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    budget_line = ensure_related(db, ProjectBudgetLine, payload.budget_line_id, project_id, "La ligne budgétaire")
    funding_source = ensure_related(db, ProjectFundingSource, payload.funding_source_id, project_id, "La source de financement")
    if budget_line is not None and budget_line.currency != payload.currency:
        raise HTTPException(status_code=422, detail="La devise de la dépense doit correspondre à celle de la ligne budgétaire.")
    if funding_source is not None and funding_source.currency != payload.currency:
        raise HTTPException(status_code=422, detail="La devise de la dépense doit correspondre à celle de la source de financement.")
    item = ProjectExpenditure(project_id=project_id, created_by_user_id=user.id, **payload.model_dump())
    db.add(item); db.flush()
    record(db, project_id, "expenditure", item.id, "submitted_for_review", user.email, "Dépense enregistrée comme non vérifiée.")
    db.commit(); db.refresh(item)
    return expenditure_view(item)


@router.post("/budget/expenditures/{expenditure_id}/review")
def review_expenditure(expenditure_id: int, payload: ExpenditureReviewInput,
    user: User = Depends(require_roles("admin", "reviewer")), db: Session = Depends(get_db)):
    item = db.get(ProjectExpenditure, expenditure_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Dépense introuvable")
    ensure_project(db, item.project_id, user)
    if item.verification_status != "unverified":
        raise HTTPException(status_code=409, detail="Cette dépense a déjà été examinée.")
    item.verification_status = payload.decision
    item.verified_by_user_id = user.id
    item.verified_at = datetime.now(timezone.utc)
    record(db, item.project_id, "expenditure", item.id, payload.decision, user.email, payload.comment)
    db.commit(); db.refresh(item)
    return expenditure_view(item)


@router.post("/budget/lines/{line_id}/validate")
def validate_budget_line(line_id: int,
    user: User = Depends(require_roles("admin", "reviewer")), db: Session = Depends(get_db)):
    item = db.get(ProjectBudgetLine, line_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Ligne budgétaire introuvable")
    ensure_project(db, item.project_id, user)
    if item.status != "draft":
        raise HTTPException(status_code=409, detail="Cette ligne budgétaire n'est plus en brouillon.")
    item.status = "validated"
    item.validated_by_user_id = user.id
    item.validated_at = datetime.now(timezone.utc)
    record(db, item.project_id, "budget_line", item.id, "validated", user.email, "Ligne budgétaire validée par un utilisateur habilité.")
    db.commit()
    db.refresh(item)
    return line_view(item)
