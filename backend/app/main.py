from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models, domain_models, diagnostic_models, results_models, planning_models, budget_models, monitoring_models, risk_governance_models, document_models, document_models
from .routers.projects import router as projects_router
from .routers.domain import router as domain_router
from .routers.dashboard import router as dashboard_router
from .routers.auth import router as auth_router
from .routers.diagnostic import router as diagnostic_router
from .routers.results import router as results_router
from .routers.planning import router as planning_router
from .routers.budget import router as budget_router
from .routers.monitoring import router as monitoring_router
from .routers.risk_governance import router as risk_governance_router
from .routers.documents import router as documents_router
from .routers.documents import router as documents_router


app = FastAPI(
    title="PROJETA AI API",
    description="API de gestion et de conception de projets.",
    version="0.4.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok", "application": "PROJETA AI API"}


app.include_router(auth_router, prefix="/api/v1")
app.include_router(projects_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(diagnostic_router, prefix="/api/v1")
app.include_router(results_router, prefix="/api/v1")
app.include_router(planning_router, prefix="/api/v1")
app.include_router(budget_router, prefix="/api/v1")
app.include_router(domain_router, prefix="/api/v1")
app.include_router(monitoring_router, prefix="/api/v1")
app.include_router(risk_governance_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
