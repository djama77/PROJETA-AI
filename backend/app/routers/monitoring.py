from datetime import datetime, timezone
import json
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, User
from ..results_models import ProjectResult, LogframeEntry
from ..monitoring_models import ProjectIndicator, IndicatorObservation
from ..monitoring_schemas import IndicatorInput, ObservationInput, ObservationReviewInput
from ..domain_models import AuditEvent
from ..security import get_current_user, require_roles

router = APIRouter(tags=["Monitoring and evaluation"])


def ensure_project(db: Session, project_id: int, user: User):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return project


def ensure_indicator(db: Session, indicator_id: int, project_id: int):
    item = db.scalar(select(ProjectIndicator).where(ProjectIndicator.id == indicator_id, ProjectIndicator.project_id == project_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Indicateur introuvable")
    return item


def indicator_view(db: Session, item: ProjectIndicator):
    observations = list(db.scalars(select(IndicatorObservation).where(
        IndicatorObservation.indicator_id == item.id
    ).order_by(IndicatorObservation.period_end)).all())
    verified = [obs for obs in observations if obs.verification_status == "verified"]
    latest = verified[-1] if verified else None
    progress = None
    if latest is not None and item.baseline is not None and item.target != item.baseline:
        if item.direction == "increase":
            progress = (Decimal(latest.value) - Decimal(item.baseline)) / (Decimal(item.target) - Decimal(item.baseline)) * 100
        else:
            progress = (Decimal(item.baseline) - Decimal(latest.value)) / (Decimal(item.baseline) - Decimal(item.target)) * 100
    return {
        "id": item.id, "project_id": item.project_id, "result_id": item.result_id,
        "logframe_entry_id": item.logframe_entry_id, "code": item.code, "name": item.name,
        "definition": item.definition, "unit": item.unit,
        "baseline": str(item.baseline) if item.baseline is not None else None,
        "target": str(item.target), "direction": item.direction, "frequency": item.frequency,
        "verification_source": item.verification_source, "disaggregation": item.disaggregation,
        "status": item.status, "latest_verified_value": str(latest.value) if latest else None,
        "latest_verified_period": latest.period_end.isoformat() if latest else None,
        "progress_percent": str(progress.quantize(Decimal("0.01"))) if progress is not None else None,
        "observations": [{
            "id": obs.id, "period_start": obs.period_start.isoformat(), "period_end": obs.period_end.isoformat(),
            "value": str(obs.value), "disaggregation_values": json.loads(obs.disaggregation_values) if obs.disaggregation_values else None, "source_reference": obs.source_reference, "comment": obs.comment,
            "verification_status": obs.verification_status
        } for obs in observations]
    }


@router.get("/projects/{project_id}/monitoring")
def read_monitoring(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    indicators = list(db.scalars(select(ProjectIndicator).where(
        ProjectIndicator.project_id == project_id
    ).order_by(ProjectIndicator.id)).all())
    result = [indicator_view(db, item) for item in indicators]
    return {
        "indicators": result,
        "summary": {
            "total": len(result),
            "validated": sum(1 for item in result if item["status"] == "validated"),
            "observations_pending": sum(1 for item in result for obs in item["observations"] if obs["verification_status"] == "unverified"),
            "observations_verified": sum(1 for item in result for obs in item["observations"] if obs["verification_status"] == "verified"),
        }
    }


@router.post("/projects/{project_id}/monitoring/indicators", status_code=201)
def create_indicator(project_id: int, payload: IndicatorInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    if payload.result_id is not None:
        result = db.scalar(select(ProjectResult).where(ProjectResult.id == payload.result_id, ProjectResult.project_id == project_id))
        if result is None:
            raise HTTPException(status_code=422, detail="Le résultat sélectionné n'appartient pas à ce projet.")
    if payload.logframe_entry_id is not None:
        entry = db.scalar(select(LogframeEntry).where(LogframeEntry.id == payload.logframe_entry_id, LogframeEntry.project_id == project_id))
        if entry is None:
            raise HTTPException(status_code=422, detail="La ligne du cadre logique sélectionnée n'appartient pas à ce projet.")
    duplicate = db.scalar(select(ProjectIndicator).where(ProjectIndicator.project_id == project_id, ProjectIndicator.code == payload.code))
    if duplicate is not None:
        raise HTTPException(status_code=409, detail="Ce code d'indicateur existe déjà pour ce projet.")
    item = ProjectIndicator(project_id=project_id, created_by_user_id=user.id, **payload.model_dump())
    db.add(item); db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="monitoring_indicator", entity_id=item.id,
        action="created", actor=user.email, details="Indicateur créé en brouillon."))
    db.commit(); db.refresh(item)
    return indicator_view(db, item)


@router.post("/monitoring/indicators/{indicator_id}/validate")
def validate_indicator(indicator_id: int,
    user: User = Depends(require_roles("admin", "reviewer")), db: Session = Depends(get_db)):
    item = db.get(ProjectIndicator, indicator_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Indicateur introuvable")
    ensure_project(db, item.project_id, user)
    if item.status != "draft":
        raise HTTPException(status_code=409, detail="Cet indicateur a déjà été examiné.")
    item.status = "validated"
    item.validated_by_user_id = user.id
    item.validated_at = datetime.now(timezone.utc)
    db.add(AuditEvent(project_id=item.project_id, entity_type="monitoring_indicator", entity_id=item.id,
        action="validated", actor=user.email, details="Indicateur validé par un utilisateur habilité."))
    db.commit(); db.refresh(item)
    return indicator_view(db, item)


@router.post("/projects/{project_id}/monitoring/indicators/{indicator_id}/observations", status_code=201)
def create_observation(project_id: int, indicator_id: int, payload: ObservationInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    indicator = ensure_indicator(db, indicator_id, project_id)
    if indicator.status != "validated":
        raise HTTPException(status_code=409, detail="L'indicateur doit être validé avant la saisie des réalisations.")
    if db.scalar(select(IndicatorObservation).where(
        IndicatorObservation.indicator_id == indicator_id,
        IndicatorObservation.period_end == payload.period_end
    )) is not None:
        raise HTTPException(status_code=409, detail="Une observation existe déjà pour cette date de clôture.")
    if payload.disaggregation_values is not None and not indicator.disaggregation:
        raise HTTPException(status_code=422, detail="Les valeurs désagrégées nécessitent une dimension de désagrégation définie sur l’indicateur.")
    observation_data = payload.model_dump(exclude={"disaggregation_values"})
    item = IndicatorObservation(
        indicator_id=indicator_id, entered_by_user_id=user.id,
        disaggregation_values=json.dumps({key: str(value) for key, value in (payload.disaggregation_values or {}).items()}, ensure_ascii=False) if payload.disaggregation_values is not None else None,
        **observation_data
    )
    db.add(item); db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="indicator_observation", entity_id=item.id,
        action="submitted_for_review", actor=user.email, details="Valeur observée enregistrée comme non vérifiée."))
    db.commit(); db.refresh(item)
    return indicator_view(db, indicator)


@router.post("/monitoring/observations/{observation_id}/review")
def review_observation(observation_id: int, payload: ObservationReviewInput,
    user: User = Depends(require_roles("admin", "reviewer")), db: Session = Depends(get_db)):
    item = db.get(IndicatorObservation, observation_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Observation introuvable")
    indicator = db.get(ProjectIndicator, item.indicator_id)
    ensure_project(db, indicator.project_id, user)
    if item.verification_status != "unverified":
        raise HTTPException(status_code=409, detail="Cette observation a déjà été examinée.")
    item.verification_status = payload.decision
    item.reviewed_by_user_id = user.id
    item.reviewed_at = datetime.now(timezone.utc)
    db.add(AuditEvent(project_id=indicator.project_id, entity_type="indicator_observation", entity_id=item.id,
        action=payload.decision, actor=user.email, details=payload.comment or "Revue humaine effectuée."))
    db.commit(); db.refresh(item)
    return indicator_view(db, indicator)
