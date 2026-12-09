"""
Módulo de Analítica y Dashboard
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from app.database import get_db
from app.models import User, DailyQuestionnaire, ActiveBreak
from app.services.security import get_current_user

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_metrics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "gerente", "coordinador"]:
        raise HTTPException(status_code=403, detail="No autorizado")
    
    today = datetime.utcnow().date()
    
    total_users = db.query(User).filter(User.is_active == True).count()
    active_today = db.query(DailyQuestionnaire).filter(
        func.date(DailyQuestionnaire.completed_at) == today
    ).distinct(DailyQuestionnaire.user_id).count()
    
    avg_stress = db.query(func.avg(DailyQuestionnaire.stress_level)).scalar() or 0
    avg_fatigue = db.query(func.avg(DailyQuestionnaire.fatigue_level)).scalar() or 0
    
    high_risk = db.query(DailyQuestionnaire).filter(
        DailyQuestionnaire.risk_category == "alto",
        func.date(DailyQuestionnaire.completed_at) == today
    ).distinct(DailyQuestionnaire.user_id).count()
    
    return {
        "total_users": total_users,
        "active_today": active_today,
        "average_stress": round(float(avg_stress), 2),
        "average_fatigue": round(float(avg_fatigue), 2),
        "high_risk_users": high_risk
    }