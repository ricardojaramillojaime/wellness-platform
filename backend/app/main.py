"""
Plataforma Digital de Bienestar Laboral para Call Centers
Backend principal - FastAPI
"""

from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api import analytics, audit, auth, gamification, privacy, reports, shifts, sst, users, wellness
from app.config import settings
from app.database import get_db

# El esquema de la base de datos lo gestiona Alembic: `alembic upgrade head`

app = FastAPI(
    title="Wellness Platform API",
    description="Plataforma de Bienestar Laboral para Call Centers",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Autenticación"])
app.include_router(users.router, prefix="/api/users", tags=["Usuarios"])
app.include_router(wellness.router, prefix="/api/wellness", tags=["Bienestar"])
app.include_router(privacy.router, prefix="/api/privacy", tags=["Privacidad"])
app.include_router(shifts.router, prefix="/api/shifts", tags=["Turnos"])
app.include_router(sst.router, prefix="/api/sst", tags=["SST"])
app.include_router(audit.router, prefix="/api/audit", tags=["Auditoría"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analítica"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reportes"])
app.include_router(gamification.router, prefix="/api/gamification", tags=["Gamificación"])


@app.get("/")
def root():
    return {
        "status": "healthy",
        "service": "Wellness Platform API",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")
    return {"status": "ok", "database": "connected"}
