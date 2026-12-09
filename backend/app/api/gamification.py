"""
Módulo de Gamificación
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.security import get_current_user

router = APIRouter()

@router.get("/profile")
async def get_gamification_profile(current_user=Depends(get_current_user)):
    return {
        "total_points": 0,
        "weekly_points": 0,
        "level": 1,
        "badges": []
    }