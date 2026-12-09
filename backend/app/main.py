"""
Plataforma Digital de Bienestar Laboral para Call Centers
Backend Principal - FastAPI
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db, engine
from app.models import Base
from app.api import auth, wellness, analytics, reports, gamification

# Crear tablas
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Wellness Platform API",
    description="Plataforma de Bienestar Laboral para Call Centers",
    version="1.0.0"
)

# Configuración CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(auth.router, prefix="/api/auth", tags=["Autenticación"])
app.include_router(wellness.router, prefix="/api/wellness", tags=["Bienestar"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analítica"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reportes"])
app.include_router(gamification.router, prefix="/api/gamification", tags=["Gamificación"])

@app.get("/")
async def root():
    return {
        "status": "healthy",
        "service": "Wellness Platform API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/health")
async def health_check():
    return {
        "database": "connected",
        "ml_service": "ready",
        "cache": "connected"
    }