from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.api.v1 import stations, electricity, upload

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="POP Electricity Monitoring System — Phase 1",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS for local development frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stations.router, prefix="/api/v1")
app.include_router(electricity.router, prefix="/api/v1")
app.include_router(upload.router, prefix="/api/v1")


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "version": settings.app_version}
