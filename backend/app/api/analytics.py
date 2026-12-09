"""Analytics: aggregated metrics for coordinators, managers and admins."""

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DailyQuestionnaire, User
from app.services.security import require_roles

router = APIRouter()


@router.get("/dashboard")
def get_dashboard_metrics(
    _: User = Depends(require_roles("admin", "gerente", "coordinador")),
    db: Session = Depends(get_db),
):
    today = datetime.utcnow().date()
    today_filter = func.date(DailyQuestionnaire.completed_at) == today

    total_users = db.query(func.count(User.id)).filter(User.is_active.is_(True)).scalar()
    active_today = (
        db.query(func.count(func.distinct(DailyQuestionnaire.user_id)))
        .filter(today_filter)
        .scalar()
    )
    high_risk = (
        db.query(func.count(func.distinct(DailyQuestionnaire.user_id)))
        .filter(today_filter, DailyQuestionnaire.risk_category == "alto")
        .scalar()
    )
    avg_stress = db.query(func.avg(DailyQuestionnaire.stress_level)).scalar() or 0
    avg_fatigue = db.query(func.avg(DailyQuestionnaire.fatigue_level)).scalar() or 0

    return {
        "total_users": total_users,
        "active_today": active_today,
        "average_stress": round(float(avg_stress), 2),
        "average_fatigue": round(float(avg_fatigue), 2),
        "high_risk_users": high_risk,
    }
