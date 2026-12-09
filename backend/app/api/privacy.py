"""Privacy by design: consent, data export and deletion (Ley 1581 de 2012)."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    ActiveBreak,
    Alert,
    Consent,
    DailyQuestionnaire,
    PulseSurvey,
    User,
)
from app.schemas import ConsentIn
from app.services.audit import POLICY_VERSION, has_consent, log_action
from app.services.security import get_current_user

router = APIRouter()


@router.get("/consent")
def get_consent(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"granted": has_consent(db, current_user.id), "policy_version": POLICY_VERSION}


@router.post("/consent")
def set_consent(
    payload: ConsentIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.add(Consent(user_id=current_user.id, policy_version=POLICY_VERSION, granted=payload.granted))
    log_action(db, current_user, "consent.granted" if payload.granted else "consent.revoked", current_user.id)
    db.commit()
    return {"granted": payload.granted, "policy_version": POLICY_VERSION}


@router.get("/export")
def export_my_data(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Right of access: everything stored about the caller, as JSON."""
    uid = current_user.id
    log_action(db, current_user, "data.export", uid)
    db.commit()

    def rows(model, order):
        return db.query(model).filter(model.user_id == uid).order_by(order).all()

    return {
        "profile": {
            "email": current_user.email,
            "full_name": current_user.full_name,
            "role": current_user.role,
            "department": current_user.department,
        },
        "consents": [
            {"granted": c.granted, "policy_version": c.policy_version, "at": c.created_at.isoformat()}
            for c in rows(Consent, Consent.created_at)
        ],
        "questionnaires": [
            {
                "at": q.completed_at.isoformat(),
                "stress": q.stress_level,
                "fatigue": q.fatigue_level,
                "emotional_state": q.emotional_state,
                "workload": q.workload_level,
                "risk": q.risk_category,
            }
            for q in rows(DailyQuestionnaire, DailyQuestionnaire.completed_at)
        ],
        "weekly_pulses": [
            {"week": p.week, "wellbeing_pct": p.score_pct} for p in rows(PulseSurvey, PulseSurvey.created_at)
        ],
        "breaks": [
            {"type": b.break_type, "minutes": b.duration_minutes, "completed": b.completed}
            for b in rows(ActiveBreak, ActiveBreak.scheduled_at)
        ],
        "alerts": [{"type": a.alert_type, "status": a.status} for a in rows(Alert, Alert.created_at)],
    }


@router.delete("/data")
def delete_my_health_data(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Right to erasure of health data. The account itself stays; consent is revoked."""
    uid = current_user.id
    counts = {
        "questionnaires": db.query(DailyQuestionnaire).filter(DailyQuestionnaire.user_id == uid).delete(),
        "weekly_pulses": db.query(PulseSurvey).filter(PulseSurvey.user_id == uid).delete(),
        "breaks": db.query(ActiveBreak).filter(ActiveBreak.user_id == uid).delete(),
        "alerts": db.query(Alert).filter(Alert.user_id == uid).delete(),
    }
    db.add(Consent(user_id=uid, policy_version=POLICY_VERSION, granted=False))
    log_action(db, current_user, "data.delete", uid, "health data erased; consent revoked")
    db.commit()
    return {"deleted": counts}
