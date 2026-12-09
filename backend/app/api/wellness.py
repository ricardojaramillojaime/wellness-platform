"""Wellness: daily questionnaire and active breaks."""

from datetime import datetime, time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActiveBreak, DailyQuestionnaire, User
from app.schemas import BreakIn, BreakOut, QuestionnaireIn, QuestionnaireOut
from app.services.security import get_current_user

router = APIRouter()


def compute_risk(data: QuestionnaireIn) -> tuple[float, str]:
    score = (
        data.stress_level
        + data.fatigue_level
        + (6 - data.emotional_state)
        + data.workload_level
    ) / 20 * 100
    if score >= 70:
        return score, "alto"
    if score >= 40:
        return score, "medio"
    return score, "bajo"


@router.post("/questionnaire", response_model=QuestionnaireOut, status_code=201)
def submit_questionnaire(
    payload: QuestionnaireIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # "Today" is the UTC day, matching how completed_at is stored.
    start_of_day = datetime.combine(datetime.utcnow().date(), time.min)
    already = (
        db.query(DailyQuestionnaire)
        .filter(
            DailyQuestionnaire.user_id == current_user.id,
            DailyQuestionnaire.completed_at >= start_of_day,
        )
        .first()
    )
    if already:
        raise HTTPException(status_code=400, detail="Ya completaste el cuestionario hoy")

    score, category = compute_risk(payload)
    entry = DailyQuestionnaire(
        user_id=current_user.id,
        **payload.model_dump(),
        risk_score=score,
        risk_category=category,
    )
    db.add(entry)
    try:
        db.commit()
    except IntegrityError:  # two requests racing: the unique index catches the second
        db.rollback()
        raise HTTPException(status_code=400, detail="Ya completaste el cuestionario hoy")
    db.refresh(entry)
    return entry


@router.get("/questionnaire/history", response_model=list[QuestionnaireOut])
def get_questionnaire_history(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return (
        db.query(DailyQuestionnaire)
        .filter(DailyQuestionnaire.user_id == current_user.id)
        .order_by(DailyQuestionnaire.completed_at.desc())
        .limit(30)
        .all()
    )


@router.post("/breaks", response_model=BreakOut, status_code=201)
def schedule_break(
    payload: BreakIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_break = ActiveBreak(
        user_id=current_user.id,
        break_type=payload.break_type,
        duration_minutes=payload.duration_minutes,
        scheduled_at=datetime.utcnow(),
    )
    db.add(new_break)
    db.commit()
    db.refresh(new_break)
    return new_break
