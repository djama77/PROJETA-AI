from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .database import Base, engine
from .routers.projects import router as projects_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initial bootstrap for the MVP. Replace with Alembic migrations before production.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="PROJETA AI API",
    description="API de gestion et de conception de projets.",
    version="0.1.0",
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


app.include_router(projects_router, prefix="/api/v1")
