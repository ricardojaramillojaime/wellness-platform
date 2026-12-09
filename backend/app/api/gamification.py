"""Gamification: points and levels derived from real activity (no ranking, no penalties)."""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActiveBreak, DailyQuestionnaire, User
from app.services.security import get_current_user

router = APIRouter()

POINTS_PER_BREAK = 10
POINTS_PER_QUESTIONNAIRE = 5
POINTS_PER_LEVEL = 100


@router.get("/profile")
def get_gamification_profile(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    week_ago = datetime.utcnow() - timedelta(days=7)

    def breaks(since=None):
        q = db.query(func.count(ActiveBreak.id)).filter(
            ActiveBreak.user_id == current_user.id, ActiveBreak.completed.is_(True)
        )
        return q.filter(ActiveBreak.completed_at >= since).scalar() if since else q.scalar()

    def questionnaires(since=None):
        q = db.query(func.count(DailyQuestionnaire.id)).filter(
            DailyQuestionnaire.user_id == current_user.id
        )
        return q.filter(DailyQuestionnaire.completed_at >= since).scalar() if since else q.scalar()

    total_breaks, total_q = breaks(), questionnaires()
    total = total_breaks * POINTS_PER_BREAK + total_q * POINTS_PER_QUESTIONNAIRE
    weekly = breaks(week_ago) * POINTS_PER_BREAK + questionnaires(week_ago) * POINTS_PER_QUESTIONNAIRE

    badges = []
    if total_q >= 1:
        badges.append({"id": "first_checkin", "name": "Primer registro"})
    if total_q >= 7:
        badges.append({"id": "week_checkin", "name": "7 registros"})
    if total_breaks >= 1:
        badges.append({"id": "first_break", "name": "Primera pausa"})
    if total_breaks >= 10:
        badges.append({"id": "ten_breaks", "name": "10 pausas"})

    return {
        "total_points": total,
        "weekly_points": weekly,
        "level": total // POINTS_PER_LEVEL + 1,
        "points_to_next_level": POINTS_PER_LEVEL - total % POINTS_PER_LEVEL,
        "badges": badges,
    }
