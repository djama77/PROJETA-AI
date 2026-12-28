from datetime import datetime, timezone
from pathlib import Path
import hashlib
import mimetypes
import os
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, User
from ..domain_models import AuditEvent
from ..document_models import ProjectDocument
from ..document_extraction import extract_text
from ..security import get_current_user, require_roles

router = APIRouter(tags=["Document library"])
MAX_FILE_SIZE = 15 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".csv"}
ALLOWED_CATEGORIES = {
    "gestion-projet", "diagnostic", "cadre-logique", "planification",
    "budget", "suivi-evaluation", "reference-institutionnelle", "other"
}


def storage_root() -> Path:
    root = Path(os.getenv("PROJETA_DOCUMENT_STORAGE_DIR", "./storage/documents")).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def ensure_project(db: Session, project_id: int, user: User):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == user.organization_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return project


def document_view(item: ProjectDocument, include_text: bool = False):
    result = {
        "id": item.id, "project_id": item.project_id, "original_filename": item.original_filename,
        "extension": item.extension, "media_type": item.media_type, "size_bytes": item.size_bytes,
        "sha256": item.sha256, "category": item.category, "description": item.description,
        "extraction_status": item.extraction_status, "extraction_error": item.extraction_error,
        "created_at": item.created_at.isoformat(),
    }
    if include_text:
        result["extracted_text"] = item.extracted_text
    return result


def safe_filename(value: str) -> str:
    name = value.replace("\\", "/").split("/")[-1]
    name = "".join(character for character in name if character.isprintable()).strip()
    return (name or "document")[:255]


def check_file_signature(extension: str, data: bytes):
    if extension == ".pdf" and not data.startswith(b"%PDF-"):
        raise HTTPException(status_code=415, detail="Le contenu du fichier ne correspond pas à un PDF valide.")
    if extension in {".docx", ".xlsx", ".pptx"} and not data.startswith(b"PK"):
        raise HTTPException(status_code=415, detail="Le contenu du fichier Office n'est pas une archive valide.")
    if extension in {".txt", ".csv"} and b"\x00" in data:
        raise HTTPException(status_code=415, detail="Le fichier texte contient des données binaires.")


@router.get("/documents")
def list_documents(project_id: int | None = None, category: str | None = None, q: str | None = None,
    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = select(ProjectDocument).where(ProjectDocument.organization_id == user.organization_id)
    if project_id is not None:
        ensure_project(db, project_id, user)
        query = query.where(ProjectDocument.project_id == project_id)
    if category:
        query = query.where(ProjectDocument.category == category)
    if q and q.strip():
        term = "%" + q.strip()[:100] + "%"
        query = query.where(ProjectDocument.original_filename.ilike(term))
    items = list(db.scalars(query.order_by(ProjectDocument.created_at.desc(), ProjectDocument.id.desc())).all())
    return {"items": [document_view(item) for item in items], "total": len(items)}


@router.post("/documents", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    category: str = Form("other"),
    project_id: int | None = Form(None),
    description: str | None = Form(None),
    user: User = Depends(require_roles("admin", "project_manager", "editor")),
    db: Session = Depends(get_db),
):
    filename = safe_filename(file.filename or "document")
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=415, detail="Format non accepté. Utilisez PDF, DOCX, XLSX, PPTX, TXT ou CSV.")
    if category not in ALLOWED_CATEGORIES:
        raise HTTPException(status_code=422, detail="Catégorie documentaire inconnue.")
    if project_id is not None:
        ensure_project(db, project_id, user)

    data = await file.read(MAX_FILE_SIZE + 1)
    await file.close()
    if not data:
        raise HTTPException(status_code=422, detail="Le fichier est vide.")
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="La taille maximale autorisée est de 15 Mo.")
    check_file_signature(extension, data)

    digest = hashlib.sha256(data).hexdigest()
    duplicate_query = select(ProjectDocument).where(
        ProjectDocument.organization_id == user.organization_id,
        ProjectDocument.sha256 == digest
    )
    duplicate_query = duplicate_query.where(
        ProjectDocument.project_id.is_(None) if project_id is None else ProjectDocument.project_id == project_id
    )
    if db.scalar(duplicate_query) is not None:
        raise HTTPException(status_code=409, detail="Ce document existe déjà dans cet espace de projet.")

    stored_filename = uuid.uuid4().hex + extension
    path = storage_root() / stored_filename
    path.write_bytes(data)
    extracted, extraction_status, extraction_error = extract_text(filename, data)
    item = ProjectDocument(
        organization_id=user.organization_id, project_id=project_id,
        original_filename=filename, stored_filename=stored_filename, extension=extension[1:],
        media_type=file.content_type or mimetypes.guess_type(filename)[0] or "application/octet-stream",
        size_bytes=len(data), sha256=digest, category=category,
        description=(description or "").strip()[:5000] or None,
        extraction_status=extraction_status, extracted_text=extracted,
        extraction_error=extraction_error, uploaded_by_user_id=user.id
    )
    try:
        db.add(item); db.flush()
        if project_id is not None:
            db.add(AuditEvent(project_id=project_id, entity_type="project_document", entity_id=item.id,
                action="uploaded", actor=user.email, details=f"Document ajouté : {filename}"))
        db.commit(); db.refresh(item)
    except Exception:
        db.rollback()
        path.unlink(missing_ok=True)
        raise
    return document_view(item)


@router.get("/documents/{document_id}")
def read_document(document_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(ProjectDocument).where(
        ProjectDocument.id == document_id, ProjectDocument.organization_id == user.organization_id
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Document introuvable")
    return document_view(item, include_text=True)


@router.get("/documents/{document_id}/download")
def download_document(document_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(ProjectDocument).where(
        ProjectDocument.id == document_id, ProjectDocument.organization_id == user.organization_id
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Document introuvable")
    root = storage_root()
    path = (root / item.stored_filename).resolve()
    if path.parent != root or not path.is_file():
        raise HTTPException(status_code=404, detail="Fichier documentaire indisponible sur le stockage.")
    return FileResponse(path, media_type=item.media_type, filename=item.original_filename)


@router.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: int,
    user: User = Depends(require_roles("admin", "project_manager", "editor")), db: Session = Depends(get_db)):
    item = db.scalar(select(ProjectDocument).where(
        ProjectDocument.id == document_id, ProjectDocument.organization_id == user.organization_id
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Document introuvable")
    if item.project_id is not None:
        db.add(AuditEvent(project_id=item.project_id, entity_type="project_document", entity_id=item.id,
            action="deleted", actor=user.email, details=f"Document supprimé : {item.original_filename}"))
    path = (storage_root() / item.stored_filename).resolve()
    if path.parent == storage_root():
        path.unlink(missing_ok=True)
    db.delete(item); db.commit()
    return None
