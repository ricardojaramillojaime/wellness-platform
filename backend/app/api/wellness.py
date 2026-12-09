"""Wellness: daily questionnaire, active breaks and the employee summary."""

from datetime import date, datetime, time, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActiveBreak, Alert, DailyQuestionnaire, PulseSurvey, User
from app.schemas import BreakIn, BreakOut, PulseIn, PulseOut, QuestionnaireIn, QuestionnaireOut
from app.services.audit import require_consent
from app.services.security import get_current_user

router = APIRouter()


def _start_of_today() -> datetime:
    # "Today" is the UTC day, matching how completed_at is stored.
    return datetime.combine(datetime.utcnow().date(), time.min)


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
    require_consent(db, current_user)
    already = (
        db.query(DailyQuestionnaire)
        .filter(
            DailyQuestionnaire.user_id == current_user.id,
            DailyQuestionnaire.completed_at >= _start_of_today(),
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
    _raise_alerts(db, current_user, entry)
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


@router.get("/breaks/today", response_model=list[BreakOut])
def breaks_today(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(ActiveBreak)
        .filter(
            ActiveBreak.user_id == current_user.id,
            ActiveBreak.scheduled_at >= _start_of_today(),
        )
        .order_by(ActiveBreak.scheduled_at.desc())
        .all()
    )


@router.post("/breaks/{break_id}/complete", response_model=BreakOut)
def complete_break(
    break_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(ActiveBreak)
        .filter(ActiveBreak.id == break_id, ActiveBreak.user_id == current_user.id)
        .first()
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Pausa no encontrada")
    if item.completed:
        raise HTTPException(status_code=400, detail="La pausa ya estaba completada")
    item.completed = True
    item.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(item)
    return item


@router.get("/summary")
def my_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today_q = (
        db.query(DailyQuestionnaire)
        .filter(
            DailyQuestionnaire.user_id == current_user.id,
            DailyQuestionnaire.completed_at >= _start_of_today(),
        )
        .first()
    )
    todays_breaks = (
        db.query(ActiveBreak)
        .filter(
            ActiveBreak.user_id == current_user.id,
            ActiveBreak.scheduled_at >= _start_of_today(),
        )
        .all()
    )
    return {
        "answered_today": today_q is not None,
        "today_risk": today_q.risk_category if today_q else None,
        "today_risk_score": today_q.risk_score if today_q else None,
        "breaks_today": len(todays_breaks),
        "breaks_completed_today": sum(1 for b in todays_breaks if b.completed),
    }


def _raise_alerts(db: Session, user: User, entry: DailyQuestionnaire) -> None:
    """Open a case for the SST professional on high risk or 3 consecutive days at medium/high."""
    today = entry.completed_at.date()
    already_today = (
        db.query(Alert)
        .filter(Alert.user_id == user.id, Alert.created_at >= datetime.combine(today, time.min))
        .first()
    )
    if already_today:
        return

    if entry.risk_category == "alto":
        db.add(
            Alert(
                user_id=user.id,
                alert_type="riesgo_alto",
                severity="alta",
                message="Cuestionario diario con riesgo alto.",
            )
        )
        db.commit()
        return

    last3 = (
        db.query(DailyQuestionnaire)
        .filter(DailyQuestionnaire.user_id == user.id)
        .order_by(DailyQuestionnaire.completed_at.desc())
        .limit(3)
        .all()
    )
    days = [q.completed_at.date() for q in last3]
    consecutive = len(last3) == 3 and days == [today - timedelta(days=i) for i in range(3)]
    if consecutive and all(q.risk_category in ("medio", "alto") for q in last3):
        db.add(
            Alert(
                user_id=user.id,
                alert_type="tendencia_riesgo",
                severity="media",
                message="Tres días seguidos con riesgo medio o alto.",
            )
        )
        db.commit()


# --- Weekly WHO-5 well-being index -------------------------------------------------

WHO5_ITEMS = [
    "Me he sentido alegre y de buen ánimo",
    "Me he sentido tranquilo(a) y relajado(a)",
    "Me he sentido activo(a) y enérgico(a)",
    "Me he despertado fresco(a) y descansado(a)",
    "Mi vida diaria ha tenido cosas que me interesan",
]


def _iso_week(d: date) -> str:
    year, week, _ = d.isocalendar()
    return f"{year}-W{week:02d}"


@router.get("/pulse/latest")
def latest_pulse(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    last = (
        db.query(PulseSurvey)
        .filter(PulseSurvey.user_id == current_user.id)
        .order_by(PulseSurvey.created_at.desc())
        .first()
    )
    return {
        "items": WHO5_ITEMS,
        "answered_this_week": bool(last and last.week == _iso_week(datetime.utcnow().date())),
        "latest": PulseOut.model_validate(last) if last else None,
    }


@router.post("/pulse", response_model=PulseOut, status_code=201)
def submit_pulse(
    payload: PulseIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_consent(db, current_user)
    week = _iso_week(datetime.utcnow().date())
    if db.query(PulseSurvey).filter(PulseSurvey.user_id == current_user.id, PulseSurvey.week == week).first():
        raise HTTPException(status_code=400, detail="Ya respondiste el pulso de esta semana")
    raw = payload.q1 + payload.q2 + payload.q3 + payload.q4 + payload.q5
    entry = PulseSurvey(user_id=current_user.id, week=week, **payload.model_dump(), score_pct=raw * 4)
    db.add(entry)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Ya respondiste el pulso de esta semana")
    db.refresh(entry)
    return entry
