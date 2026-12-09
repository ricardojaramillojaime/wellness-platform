"""
Módulo de Bienestar - Cuestionarios y Pausas Activas
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, date
from typing import List

from app.database import get_db
from app.models import User, DailyQuestionnaire, ActiveBreak
from app.services.security import get_current_user

router = APIRouter()

@router.post("/questionnaire")
async def submit_questionnaire(
    stress_level: int,
    fatigue_level: int,
    emotional_state: int,
    workload_level: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verificar si ya completó hoy
    today = date.today()
    existing = db.query(DailyQuestionnaire).filter(
        DailyQuestionnaire.user_id == current_user.id,
        DailyQuestionnaire.completed_at >= datetime.combine(today, datetime.min.time())
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Ya completaste el cuestionario hoy")
    
    # Calcular riesgo
    risk_score = (stress_level + fatigue_level + (6 - emotional_state) + workload_level) / 20 * 100
    
    if risk_score >= 70:
        risk_category = "alto"
    elif risk_score >= 40:
        risk_category = "medio"
    else:
        risk_category = "bajo"
    
    new_questionnaire = DailyQuestionnaire(
        user_id=current_user.id,
        stress_level=stress_level,
        fatigue_level=fatigue_level,
        emotional_state=emotional_state,
        workload_level=workload_level,
        risk_score=risk_score,
        risk_category=risk_category
    )
    
    db.add(new_questionnaire)
    db.commit()
    db.refresh(new_questionnaire)
    
    return {
        "id": str(new_questionnaire.id),
        "risk_score": risk_score,
        "risk_category": risk_category,
        "message": "Cuestionario completado exitosamente"
    }

@router.get("/questionnaire/history")
async def get_questionnaire_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    questionnaires = db.query(DailyQuestionnaire).filter(
        DailyQuestionnaire.user_id == current_user.id
    ).order_by(DailyQuestionnaire.completed_at.desc()).limit(30).all()
    
    return questionnaires

@router.post("/breaks")
async def schedule_break(
    break_type: str,
    duration_minutes: int = 5,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_break = ActiveBreak(
        user_id=current_user.id,
        break_type=break_type,
        duration_minutes=duration_minutes,
        scheduled_at=datetime.utcnow()
    )
    
    db.add(new_break)
    db.commit()
    db.refresh(new_break)
    
    return new_break