from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models, diagnostic_models, results_models, planning_models, budget_models, monitoring_models, risk_governance_models, document_models  # noqa: F401
from app.database import Base, get_db
from app.models import Membership, Organization, Project, User
from app.routers.documents import router as documents_router
from app.security import create_access_token


def build_client(monkeypatch, tmp_path):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "documents-test-secret-key-at-least-32-characters")
    monkeypatch.setenv("PROJETA_DOCUMENT_STORAGE_DIR", str(tmp_path))
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    with TestingSession() as db:
        org = Organization(name="Documents organisation")
        foreign_org = Organization(name="Foreign documents organisation")
        db.add_all([org, foreign_org]); db.flush()
        user = User(full_name="Document Admin", email="document-admin@example.test", password_hash="hash", organization_id=org.id, is_active=True)
        foreign = User(full_name="Foreign Admin", email="foreign-doc@example.test", password_hash="hash", organization_id=foreign_org.id, is_active=True)
        db.add_all([user, foreign]); db.flush()
        db.add_all([
            Membership(user_id=user.id, organization_id=org.id, role="admin", is_active=True),
            Membership(user_id=foreign.id, organization_id=foreign_org.id, role="admin", is_active=True),
        ])
        project = Project(title="Document project", stage="diagnostic", organization_id=org.id, created_by_user_id=user.id)
        foreign_project = Project(title="Foreign document project", stage="diagnostic", organization_id=foreign_org.id, created_by_user_id=foreign.id)
        db.add_all([project, foreign_project]); db.commit()
        project_id, foreign_project_id = project.id, foreign_project.id
        token = create_access_token(user.id, org.id, "admin", user.token_version)
        foreign_token = create_access_token(foreign.id, foreign_org.id, "admin", foreign.token_version)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app = FastAPI()
    app.include_router(documents_router, prefix="/api/v1")
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    return client, engine, TestingSession, token, foreign_token, project_id, foreign_project_id


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_upload_extract_preview_and_download_text_file(monkeypatch, tmp_path):
    client, engine, TestingSession, token, _, project_id, _ = build_client(monkeypatch, tmp_path)
    response = client.post("/api/v1/documents", headers=auth(token), data={
        "category": "diagnostic", "project_id": str(project_id), "description": "Rapport de diagnostic"
    }, files={"file": ("rapport.txt", b"Diagnostic territorial et besoins des populations locales.", "text/plain")})
    assert response.status_code == 201
    item = response.json()
    assert item["extraction_status"] == "extracted"
    detail = client.get(f"/api/v1/documents/{item['id']}", headers=auth(token))
    assert "Diagnostic territorial" in detail.json()["extracted_text"]
    downloaded = client.get(f"/api/v1/documents/{item['id']}/download", headers=auth(token))
    assert downloaded.status_code == 200
    assert downloaded.content.startswith(b"Diagnostic territorial")
    client.close(); engine.dispose()


def test_duplicate_and_invalid_file_are_rejected(monkeypatch, tmp_path):
    client, engine, TestingSession, token, _, project_id, _ = build_client(monkeypatch, tmp_path)
    payload = {"file": ("note.txt", b"Document de reference pour le projet.", "text/plain")}
    first = client.post("/api/v1/documents", headers=auth(token), data={"project_id": str(project_id)}, files=payload)
    assert first.status_code == 201
    duplicate = client.post("/api/v1/documents", headers=auth(token), data={"project_id": str(project_id)}, files=payload)
    assert duplicate.status_code == 409
    unsupported = client.post("/api/v1/documents", headers=auth(token), files={"file": ("programme.exe", b"binary", "application/octet-stream")})
    assert unsupported.status_code == 415
    wrong_signature = client.post("/api/v1/documents", headers=auth(token), files={"file": ("faux.pdf", b"not a pdf", "application/pdf")})
    assert wrong_signature.status_code == 415
    client.close(); engine.dispose()


def test_documents_are_isolated_between_organizations(monkeypatch, tmp_path):
    client, engine, TestingSession, token, foreign_token, project_id, foreign_project_id = build_client(monkeypatch, tmp_path)
    created = client.post("/api/v1/documents", headers=auth(token), data={"project_id": str(project_id)}, files={
        "file": ("shared.txt", b"Document appartenant a la premiere organisation.", "text/plain")
    })
    document_id = created.json()["id"]
    denied = client.get(f"/api/v1/documents/{document_id}", headers=auth(foreign_token))
    assert denied.status_code == 404
    wrong_project = client.post("/api/v1/documents", headers=auth(token), data={"project_id": str(foreign_project_id)}, files={
        "file": ("wrong.txt", b"Projet d'une autre organisation.", "text/plain")
    })
    assert wrong_project.status_code == 404
    listing = client.get("/api/v1/documents", headers=auth(foreign_token))
    assert listing.json()["total"] == 0
    client.close(); engine.dispose()


def test_scanned_pdf_is_flagged_for_ocr_without_claiming_text_extraction(monkeypatch, tmp_path):
    import fitz
    pdf = fitz.open()
    pdf.new_page()
    data = pdf.tobytes()
    pdf.close()
    client, engine, TestingSession, token, _, _, _ = build_client(monkeypatch, tmp_path)
    response = client.post("/api/v1/documents", headers=auth(token), files={
        "file": ("scan.pdf", data, "application/pdf")
    })
    assert response.status_code == 201
    assert response.json()["extraction_status"] == "needs_ocr"
    assert "OCR" in response.json()["extraction_error"]
    client.close(); engine.dispose()


def test_document_can_be_deleted_by_authorized_user(monkeypatch, tmp_path):
    client, engine, TestingSession, token, _, project_id, _ = build_client(monkeypatch, tmp_path)
    created = client.post("/api/v1/documents", headers=auth(token), data={"project_id": str(project_id)}, files={
        "file": ("remove.txt", b"Document temporaire de test.", "text/plain")
    })
    document_id = created.json()["id"]
    deleted = client.delete(f"/api/v1/documents/{document_id}", headers=auth(token))
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/documents/{document_id}", headers=auth(token)).status_code == 404
    client.close(); engine.dispose()
