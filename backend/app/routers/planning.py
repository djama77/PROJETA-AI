from datetime import date
from collections import defaultdict, deque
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
    durations = {}
    duration_errors = []
    for task in tasks:
        if task.duration_days is not None:
            durations[task.id] = task.duration_days
        elif task.start_date and task.end_date:
            durations[task.id] = (date.fromisoformat(task.end_date) - date.fromisoformat(task.start_date)).days + 1
        else:
            duration_errors.append(task.id)

    critical_path = {"available": False, "reason": None, "tasks": [], "project_duration_days": None}
    if not tasks:
        critical_path.update({"available": True, "reason": "Aucune tâche à planifier.", "project_duration_days": 0})
    elif duration_errors:
        critical_path["reason"] = "Durée absente pour une ou plusieurs tâches; renseigner duration_days ou les deux dates."
        critical_path["tasks_without_duration"] = duration_errors
    else:
        ids = [task.id for task in tasks]
        successors = defaultdict(list)
        indegree = {task_id: 0 for task_id in ids}
        offsets = {}
        for edge in dependencies:
            pred, succ = edge.predecessor_task_id, edge.successor_task_id
            pred_duration, succ_duration = durations[pred], durations[succ]
            if edge.dependency_type == "FS":
                offset = pred_duration + edge.lag_days
            elif edge.dependency_type == "SS":
                offset = edge.lag_days
            elif edge.dependency_type == "FF":
                offset = pred_duration - succ_duration + edge.lag_days
            else:  # SF
                offset = -succ_duration + edge.lag_days
            successors[pred].append(succ)
            indegree[succ] += 1
            offsets[(pred, succ)] = offset

        queue = deque(task_id for task_id in ids if indegree[task_id] == 0)
        order = []
        while queue:
            current = queue.popleft()
            order.append(current)
            for nxt in successors[current]:
                indegree[nxt] -= 1
                if indegree[nxt] == 0:
                    queue.append(nxt)
        if len(order) != len(ids):
            critical_path["reason"] = "Le réseau de dépendances contient un cycle."
        else:
            earliest = {task_id: 0 for task_id in ids}
            for current in order:
                for nxt in successors[current]:
                    earliest[nxt] = max(earliest[nxt], earliest[current] + offsets[(current, nxt)])
            project_duration = max(earliest[task_id] + durations[task_id] for task_id in ids)
            latest = {task_id: project_duration - durations[task_id] for task_id in ids}
            for current in reversed(order):
                if successors[current]:
                    latest[current] = min(latest[current], min(latest[nxt] - offsets[(current, nxt)] for nxt in successors[current]))
            task_by_id = {task.id: task for task in tasks}
            path_rows = []
            for task_id in order:
                slack = latest[task_id] - earliest[task_id]
                path_rows.append({
                    "task_id": task_id, "code": task_by_id[task_id].code,
                    "title": task_by_id[task_id].title,
                    "earliest_start_day": earliest[task_id] + 1,
                    "earliest_finish_day": earliest[task_id] + durations[task_id],
                    "latest_start_day": latest[task_id] + 1,
                    "slack_days": slack, "is_critical": slack == 0,
                })
            critical_path = {
                "available": True, "reason": None,
                "project_duration_days": project_duration,
                "tasks": path_rows,
                "critical_task_ids": [row["task_id"] for row in path_rows if row["is_critical"]],
            }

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
        "critical_path": critical_path,
    }
