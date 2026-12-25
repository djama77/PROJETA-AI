from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Project, User
from ..schemas import ProjectCreate, ProjectRead, ProjectUpdate
from ..security import get_current_user, require_roles

router = APIRouter(prefix="/projects", tags=["Projects"])

def _get_project(db: Session, project_id: int, user: User) -> Project:
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return project

@router.get("", response_model=list[ProjectRead])
def list_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list(db.scalars(select(Project).where(Project.organization_id == user.organization_id).order_by(Project.updated_at.desc())).all())

@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    project = Project(**payload.model_dump(), organization_id=user.organization_id, created_by_user_id=user.id)
    db.add(project); db.commit(); db.refresh(project)
    return project

@router.get("/{project_id}", response_model=ProjectRead)
def get_project(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _get_project(db, project_id, user)

@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(project_id: int, payload: ProjectUpdate, user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    project = _get_project(db, project_id, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit(); db.refresh(project)
    return project

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, user: User = Depends(require_roles("admin", "project_manager")), db: Session = Depends(get_db)):
    project = _get_project(db, project_id, user)
    db.delete(project); db.commit()
    return None
