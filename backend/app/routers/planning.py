from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, User
from ..domain_models import AuditEvent
from ..planning_models import ProjectTask, TaskDependency
from ..planning_schemas import TaskInput, DependencyInput
from ..security import get_current_user, require_roles

router = APIRouter(tags=["WBS and Gantt"])


def ensure_project(db: Session, project_id: int, user: User):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")


def ensure_task(db: Session, task_id: int, project_id: int):
    task = db.scalar(select(ProjectTask).where(ProjectTask.id == task_id, ProjectTask.project_id == project_id))
    if task is None:
        raise HTTPException(status_code=422, detail="La tâche sélectionnée n'appartient pas à ce projet.")
    return task


def dependency_path_exists(db: Session, project_id: int, start_id: int, target_id: int) -> bool:
    # Follow successor edges from start; if target is reachable, adding target -> start creates a cycle.
    graph: dict[int, list[int]] = {}
    edges = db.scalars(select(TaskDependency).where(TaskDependency.project_id == project_id)).all()
    for edge in edges:
        graph.setdefault(edge.predecessor_task_id, []).append(edge.successor_task_id)
    pending = [start_id]
    seen = set()
    while pending:
        node = pending.pop()
        if node == target_id:
            return True
        if node in seen:
            continue
        seen.add(node)
        pending.extend(graph.get(node, []))
    return False


@router.get("/projects/{project_id}/tasks")
def list_tasks(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(ProjectTask).where(
        ProjectTask.project_id == project_id
    ).order_by(ProjectTask.sort_order, ProjectTask.id)).all())


@router.post("/projects/{project_id}/tasks", status_code=201)
def create_task(
    project_id: int,
    payload: TaskInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")),
    db: Session = Depends(get_db),
):
    ensure_project(db, project_id, user)
    if payload.parent_task_id is not None:
        ensure_task(db, payload.parent_task_id, project_id)
    if payload.code:
        existing_code = db.scalar(select(ProjectTask).where(ProjectTask.project_id == project_id, ProjectTask.code == payload.code))
        if existing_code is not None:
            raise HTTPException(status_code=409, detail="Ce code WBS est déjà utilisé dans ce projet.")
    item = ProjectTask(project_id=project_id, **payload.model_dump())
    db.add(item)
    db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="task", entity_id=item.id,
                      action="created", actor=user.email, details="Tâche WBS créée."))
    db.commit()
    db.refresh(item)
    return item


@router.get("/projects/{project_id}/dependencies")
def list_dependencies(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    return list(db.scalars(select(TaskDependency).where(
        TaskDependency.project_id == project_id
    ).order_by(TaskDependency.id)).all())


@router.post("/projects/{project_id}/dependencies", status_code=201)
def create_dependency(
    project_id: int,
    payload: DependencyInput,
    user: User = Depends(require_roles("admin", "project_manager", "editor")),
    db: Session = Depends(get_db),
):
    ensure_project(db, project_id, user)
    if payload.predecessor_task_id == payload.successor_task_id:
        raise HTTPException(status_code=422, detail="Une tâche ne peut pas dépendre d'elle-même.")
    ensure_task(db, payload.predecessor_task_id, project_id)
    ensure_task(db, payload.successor_task_id, project_id)
    existing = db.scalar(select(TaskDependency).where(
        TaskDependency.project_id == project_id,
        TaskDependency.predecessor_task_id == payload.predecessor_task_id,
        TaskDependency.successor_task_id == payload.successor_task_id,
    ))
    if existing is not None:
        raise HTTPException(status_code=409, detail="Cette dépendance existe déjà.")
    existing = db.scalar(select(TaskDependency).where(
        TaskDependency.project_id == project_id,
        TaskDependency.predecessor_task_id == payload.predecessor_task_id,
        TaskDependency.successor_task_id == payload.successor_task_id,
    ))
    if existing is not None:
        raise HTTPException(status_code=409, detail="Cette dépendance existe déjà.")
    if dependency_path_exists(db, project_id, payload.successor_task_id, payload.predecessor_task_id):
        raise HTTPException(status_code=409, detail="Cette dépendance créerait un cycle dans le réseau de tâches.")
    item = TaskDependency(project_id=project_id, **payload.model_dump())
    db.add(item)
    db.flush()
    db.add(AuditEvent(project_id=project_id, entity_type="task_dependency", entity_id=item.id,
                      action="created", actor=user.email, details="Dépendance entre tâches créée."))
    db.commit()
    db.refresh(item)
    return item


@router.get("/projects/{project_id}/gantt")
def gantt_data(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_project(db, project_id, user)
    tasks = list(db.scalars(select(ProjectTask).where(
        ProjectTask.project_id == project_id
    ).order_by(ProjectTask.sort_order, ProjectTask.id)).all())
    dependencies = list(db.scalars(select(TaskDependency).where(
        TaskDependency.project_id == project_id
    ).order_by(TaskDependency.id)).all())
    dated = [task for task in tasks if task.start_date and task.end_date]
    return {
        "project_id": project_id,
        "tasks": tasks,
        "dependencies": dependencies,
        "schedule": {
            "start_date": min((task.start_date for task in dated), default=None),
            "end_date": max((task.end_date for task in dated), default=None),
            "dated_tasks": len(dated),
            "undated_tasks": len(tasks) - len(dated),
        },
    }
