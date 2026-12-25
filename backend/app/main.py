from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models, domain_models
from .database import Base, engine
from .routers.projects import router as projects_router
from .routers.domain import router as domain_router
from .routers.dashboard import router as dashboard_router
from .routers.auth import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initial bootstrap for the MVP. Replace with Alembic migrations before production.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="PROJETA AI API",
    description="API de gestion et de conception de projets.",
    version="0.2.0",
    lifespan=lifespan,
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
app.include_router(domain_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
